package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"
)

type probePort struct {
	Port  int    `json:"port"`
	Proto string `json:"proto"`
}

// runProbe is the helper entrypoint: `portero probe tcp:16261,udp:16262`.
// It runs inside a throw-away container with host networking and prints the
// ports that cannot be bound on 0.0.0.0 as a JSON array.
func runProbe(spec string) {
	busy := []probePort{}
	for _, item := range strings.Split(spec, ",") {
		proto, ps, ok := strings.Cut(item, ":")
		port, err := strconv.Atoi(ps)
		if !ok || err != nil || port < 1 || port > 65535 {
			continue
		}
		switch proto {
		case "tcp":
			l, err := net.Listen("tcp", fmt.Sprintf("0.0.0.0:%d", port))
			if err != nil {
				busy = append(busy, probePort{port, proto})
			} else {
				l.Close()
			}
		case "udp":
			c, err := net.ListenPacket("udp", fmt.Sprintf("0.0.0.0:%d", port))
			if err != nil {
				busy = append(busy, probePort{port, proto})
			} else {
				c.Close()
			}
		}
	}
	_ = json.NewEncoder(os.Stdout).Encode(busy)
}

// probe asks Docker to run the helper in the host network namespace, which is
// the only way to see ports held by containers/processes GamePortal does not manage.
func (s *server) probe(w http.ResponseWriter, r *http.Request) {
	var req struct {
		Ports []probePort `json:"ports"`
	}
	if err := json.NewDecoder(io.LimitReader(r.Body, 1<<16)).Decode(&req); err != nil || len(req.Ports) == 0 || len(req.Ports) > 600 {
		writeErr(w, 400, "ports required (1..600)")
		return
	}
	if s.image == "" {
		writeErr(w, 501, "PORTERO_IMAGE not configured; host port probe unavailable")
		return
	}
	parts := make([]string, 0, len(req.Ports))
	for _, p := range req.Ports {
		if p.Port < 1 || p.Port > 65535 || (p.Proto != "tcp" && p.Proto != "udp") {
			writeErr(w, 400, "invalid port entry")
			return
		}
		parts = append(parts, fmt.Sprintf("%s:%d", p.Proto, p.Port))
	}
	ctx, cancel := context.WithTimeout(r.Context(), 30*time.Second)
	defer cancel()
	body := map[string]any{
		"Image":  s.image,
		"Cmd":    []string{"/portero", "probe", strings.Join(parts, ",")},
		"Labels": map[string]string{"gameportal.helper": "probe"},
		"HostConfig": map[string]any{
			"NetworkMode": "host", "Privileged": false, "CapDrop": []string{"ALL"},
			"SecurityOpt": []string{"no-new-privileges"}, "ReadonlyRootfs": true, "AutoRemove": false,
			"Memory": int64(64 << 20),
		},
	}
	var created struct {
		ID string `json:"Id"`
	}
	if err := s.docker.json(ctx, "POST", "/containers/create", body, &created); err != nil {
		fromDockerErr(w, err)
		return
	}
	defer s.docker.json(context.Background(), "DELETE", "/containers/"+created.ID+"?force=1", nil, nil)
	if err := s.docker.json(ctx, "POST", "/containers/"+created.ID+"/start", nil, nil); err != nil {
		fromDockerErr(w, err)
		return
	}
	if err := s.docker.json(ctx, "POST", "/containers/"+created.ID+"/wait", nil, nil); err != nil {
		fromDockerErr(w, err)
		return
	}
	resp, err := s.docker.do(ctx, "GET", "/containers/"+created.ID+"/logs?stdout=1&stderr=0", nil)
	if err != nil {
		fromDockerErr(w, err)
		return
	}
	defer resp.Body.Close()
	raw, _ := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
	// strip Docker's 8-byte frame headers
	var out []byte
	for len(raw) >= 8 {
		n := int(raw[4])<<24 | int(raw[5])<<16 | int(raw[6])<<8 | int(raw[7])
		if 8+n > len(raw) {
			break
		}
		out = append(out, raw[8:8+n]...)
		raw = raw[8+n:]
	}
	var busy []probePort
	if err := json.Unmarshal(out, &busy); err != nil {
		writeErr(w, 502, "probe helper returned invalid output")
		return
	}
	writeJSON(w, 200, map[string]any{"busy": busy})
}
