package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"sort"
	"strconv"
	"strings"
)

type portSpec struct {
	Host      int    `json:"host"`
	Container int    `json:"container"`
	Proto     string `json:"proto"` // tcp | udp
}

type volumeSpec struct {
	Host      string `json:"host"`
	Container string `json:"container"`
}

type createReq struct {
	InstanceID string            `json:"instance_id"`
	Image      string            `json:"image"`
	Env        map[string]string `json:"env"`
	Ports      []portSpec        `json:"ports"`
	Volumes    []volumeSpec      `json:"volumes"`
	Cmd        []string          `json:"cmd"`
	MemoryMB   int               `json:"memory_mb"`
	CPUs       float64           `json:"cpus"`
	StdinOpen  bool              `json:"stdin_open"`
	WorkingDir string            `json:"working_dir"`
	User       string            `json:"user"`
	Start      bool              `json:"start"`
	// CapAdd is intentionally limited to an allow-list; see allowedCaps.
	CapAdd []string `json:"cap_add"`
}

// Game servers rarely need more than these once everything else is dropped.
var allowedCaps = map[string]bool{"CHOWN": true, "SETUID": true, "SETGID": true, "DAC_OVERRIDE": true, "FOWNER": true}

func (s *server) create(w http.ResponseWriter, r *http.Request) {
	var req createReq
	if err := json.NewDecoder(io.LimitReader(r.Body, 1<<20)).Decode(&req); err != nil {
		writeErr(w, 400, "invalid JSON")
		return
	}
	if err := validInstanceID(req.InstanceID); err != nil {
		writeErr(w, 400, err.Error())
		return
	}
	if req.Image == "" || strings.ContainsAny(req.Image, " \t\n;&|$`\\") {
		writeErr(w, 400, "invalid image")
		return
	}
	if req.MemoryMB < 256 || req.MemoryMB > 262144 {
		writeErr(w, 400, "memory_mb must be 256..262144")
		return
	}
	if req.CPUs <= 0 || req.CPUs > 256 {
		writeErr(w, 400, "cpus must be 0..256")
		return
	}

	exposed := map[string]struct{}{}
	bindings := map[string][]map[string]string{}
	for _, p := range req.Ports {
		if p.Host < 1 || p.Host > 65535 || p.Container < 1 || p.Container > 65535 {
			writeErr(w, 400, "port out of range")
			return
		}
		if p.Proto != "tcp" && p.Proto != "udp" {
			writeErr(w, 400, "proto must be tcp or udp")
			return
		}
		key := fmt.Sprintf("%d/%s", p.Container, p.Proto)
		exposed[key] = struct{}{}
		bindings[key] = append(bindings[key], map[string]string{"HostIp": "0.0.0.0", "HostPort": strconv.Itoa(p.Host)})
	}

	var binds []string
	for _, v := range req.Volumes {
		host, err := validateHostPath(s.instancesFS, req.InstanceID, v.Host)
		if err != nil {
			writeErr(w, 400, err.Error())
			return
		}
		cpath, err := validateContainerPath(v.Container)
		if err != nil {
			writeErr(w, 400, err.Error())
			return
		}
		binds = append(binds, host+":"+cpath)
	}
	sort.Strings(binds)

	var envList []string
	for k, v := range req.Env {
		if !envKeyRe.MatchString(k) {
			writeErr(w, 400, "invalid env key "+k)
			return
		}
		envList = append(envList, k+"="+v)
	}
	sort.Strings(envList)

	var capAdd []string
	for _, c := range req.CapAdd {
		c = strings.ToUpper(c)
		if !allowedCaps[c] {
			writeErr(w, 400, "capability not allowed: "+c)
			return
		}
		capAdd = append(capAdd, c)
	}

	mem := int64(req.MemoryMB) * 1024 * 1024
	name := "gp-" + req.InstanceID
	body := map[string]any{
		"Image":        req.Image,
		"Env":          envList,
		"Cmd":          req.Cmd,
		"User":         req.User,
		"WorkingDir":   req.WorkingDir,
		"OpenStdin":    req.StdinOpen,
		"Tty":          false,
		"ExposedPorts": exposed,
		// Labels are always forced by the portero, never taken from the caller.
		"Labels": map[string]string{
			labelManaged:  valueManaged,
			labelInstance: req.InstanceID,
		},
		"HostConfig": map[string]any{
			"Binds":         binds,
			"PortBindings":  bindings,
			"Memory":        mem,
			"MemorySwap":    mem,
			"NanoCpus":      int64(req.CPUs * 1e9),
			"RestartPolicy": map[string]any{"Name": "unless-stopped"},
			// Forced hardening.
			"Privileged":  false,
			"CapDrop":     []string{"ALL"},
			"CapAdd":      capAdd,
			"SecurityOpt": []string{"no-new-privileges"},
			"PidsLimit":   int64(4096),
		},
	}
	var created struct {
		ID string `json:"Id"`
	}
	if err := s.docker.json(r.Context(), "POST", "/containers/create?"+q("name", name), body, &created); err != nil {
		fromDockerErr(w, err)
		return
	}
	if req.Start {
		if err := s.docker.json(r.Context(), "POST", "/containers/"+created.ID+"/start", nil, nil); err != nil {
			fromDockerErr(w, err)
			return
		}
	}
	writeJSON(w, 201, map[string]string{"id": created.ID, "name": name})
}
