package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strconv"
	"strings"
	"time"
)

func writeJSON(w http.ResponseWriter, code int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}

func writeErr(w http.ResponseWriter, code int, msg string) {
	writeJSON(w, code, map[string]string{"error": msg})
}

func fromDockerErr(w http.ResponseWriter, err error) {
	var de *dockerError
	if errors.As(err, &de) {
		code := de.Status
		if code < 400 {
			code = 502
		}
		writeErr(w, code, de.Message)
		return
	}
	writeErr(w, http.StatusBadGateway, err.Error())
}

type inspectResp struct {
	ID     string `json:"Id"`
	Name   string `json:"Name"`
	Config struct {
		Labels map[string]string `json:"Labels"`
	} `json:"Config"`
}

// guard resolves {id} and returns the real container id ONLY if it carries
// managed-by=gameportal. Every id-based operation goes through here.
func (s *server) guard(w http.ResponseWriter, r *http.Request) (string, bool) {
	id := r.PathValue("id")
	if !cleanID(id) {
		writeErr(w, 400, "invalid container id")
		return "", false
	}
	var ins inspectResp
	if err := s.docker.json(r.Context(), "GET", "/containers/"+id+"/json", nil, &ins); err != nil {
		var de *dockerError
		if errors.As(err, &de) && de.Status == 404 {
			writeErr(w, 404, "container not found")
			return "", false
		}
		fromDockerErr(w, err)
		return "", false
	}
	if !isManaged(ins.Config.Labels) {
		// Do not reveal that it exists.
		writeErr(w, 404, "container not found")
		return "", false
	}
	return ins.ID, true
}

func (s *server) list(w http.ResponseWriter, r *http.Request) {
	filters := `{"label":["` + labelManaged + `=` + valueManaged + `"]}`
	var out []map[string]any
	if err := s.docker.json(r.Context(), "GET", "/containers/json?"+q("all", "1", "filters", filters), nil, &out); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, out)
}

func (s *server) inspect(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	var out map[string]any
	if err := s.docker.json(r.Context(), "GET", "/containers/"+id+"/json", nil, &out); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, out)
}

func (s *server) start(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	if err := s.docker.json(r.Context(), "POST", "/containers/"+id+"/start", nil, nil); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, map[string]string{"status": "started"})
}

func (s *server) stop(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	t := "30"
	if v := r.URL.Query().Get("timeout"); v != "" {
		if n, err := strconv.Atoi(v); err == nil && n >= 0 && n <= 300 {
			t = v
		}
	}
	ctx, cancel := context.WithTimeout(r.Context(), 6*time.Minute)
	defer cancel()
	if err := s.docker.json(ctx, "POST", "/containers/"+id+"/stop?"+q("t", t), nil, nil); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, map[string]string{"status": "stopped"})
}

func (s *server) remove(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	// Volumes are bind mounts on the host and are never removed by Docker here.
	if err := s.docker.json(r.Context(), "DELETE", "/containers/"+id+"?"+q("force", "1", "v", "0"), nil, nil); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, map[string]string{"status": "removed"})
}

type resourcesReq struct {
	MemoryMB int     `json:"memory_mb"`
	CPUs     float64 `json:"cpus"`
}

func (s *server) resources(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	var req resourcesReq
	if err := json.NewDecoder(io.LimitReader(r.Body, 1<<16)).Decode(&req); err != nil {
		writeErr(w, 400, "invalid JSON")
		return
	}
	if req.MemoryMB < 256 || req.MemoryMB > 262144 || req.CPUs < 0.1 || req.CPUs > 256 {
		writeErr(w, 400, "memory_mb must be 256..262144 and cpus 0.1..256")
		return
	}
	mem := int64(req.MemoryMB) * 1024 * 1024
	body := map[string]any{
		"Memory":     mem,
		"MemorySwap": mem, // no extra swap
		"NanoCpus":   int64(req.CPUs * 1e9),
	}
	if err := s.docker.json(r.Context(), "POST", "/containers/"+id+"/update", body, nil); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, map[string]string{"status": "updated"})
}

func (s *server) logs(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	tail := "200"
	if n, err := strconv.Atoi(r.URL.Query().Get("tail")); err == nil && n > 0 && n <= 5000 {
		tail = strconv.Itoa(n)
	}
	follow := r.URL.Query().Get("follow") == "1"
	qs := q("stdout", "1", "stderr", "1", "timestamps", "1", "tail", tail, "follow", map[bool]string{true: "1", false: "0"}[follow])
	resp, err := s.docker.do(r.Context(), "GET", "/containers/"+id+"/logs?"+qs, nil)
	if err != nil {
		fromDockerErr(w, err)
		return
	}
	defer resp.Body.Close()
	if resp.StatusCode >= 300 {
		b, _ := io.ReadAll(io.LimitReader(resp.Body, 4096))
		writeErr(w, resp.StatusCode, string(b))
		return
	}
	// Docker multiplexes stdout/stderr with 8-byte frame headers (non-TTY).
	// Pass through as-is with a marker header; the web layer demuxes.
	w.Header().Set("Content-Type", "application/vnd.docker.multiplexed-stream")
	flusher, _ := w.(http.Flusher)
	buf := make([]byte, 32*1024)
	for {
		n, err := resp.Body.Read(buf)
		if n > 0 {
			_, _ = w.Write(buf[:n])
			if flusher != nil {
				flusher.Flush()
			}
		}
		if err != nil {
			return
		}
	}
}

func (s *server) stats(w http.ResponseWriter, r *http.Request) {
	id, ok := s.guard(w, r)
	if !ok {
		return
	}
	var out map[string]any
	if err := s.docker.json(r.Context(), "GET", "/containers/"+id+"/stats?"+q("stream", "0", "one-shot", "0"), nil, &out); err != nil {
		fromDockerErr(w, err)
		return
	}
	writeJSON(w, 200, out)
}

type pullReq struct {
	Image string `json:"image"`
}

// pull streams Docker's JSON progress lines (newline-delimited) so the web
// layer can forward them as SSE.
func (s *server) pull(w http.ResponseWriter, r *http.Request) {
	var req pullReq
	if err := json.NewDecoder(io.LimitReader(r.Body, 1<<14)).Decode(&req); err != nil || req.Image == "" {
		writeErr(w, 400, "image required")
		return
	}
	if strings.ContainsAny(req.Image, " \t\n;&|$`\\") {
		writeErr(w, 400, "invalid image reference")
		return
	}
	image, tag := req.Image, "latest"
	if i := strings.LastIndex(image, ":"); i > strings.LastIndex(image, "/") {
		image, tag = image[:i], image[i+1:]
	}
	resp, err := s.docker.do(r.Context(), "POST", "/images/create?"+q("fromImage", image, "tag", tag), nil)
	if err != nil {
		fromDockerErr(w, err)
		return
	}
	defer resp.Body.Close()
	if resp.StatusCode >= 300 {
		b, _ := io.ReadAll(io.LimitReader(resp.Body, 4096))
		writeErr(w, resp.StatusCode, fmt.Sprintf("pull failed: %s", string(b)))
		return
	}
	w.Header().Set("Content-Type", "application/x-ndjson")
	flusher, _ := w.(http.Flusher)
	buf := make([]byte, 8192)
	for {
		n, err := resp.Body.Read(buf)
		if n > 0 {
			_, _ = w.Write(buf[:n])
			if flusher != nil {
				flusher.Flush()
			}
		}
		if err != nil {
			return
		}
	}
}
