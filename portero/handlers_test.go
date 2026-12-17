package main

import (
	"encoding/json"
	"net"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// fakeDocker serves a minimal Docker API on a unix socket.
func fakeDocker(t *testing.T, calls *[]string) string {
	sock := filepath.Join(t.TempDir(), "d.sock")
	l, err := net.Listen("unix", sock)
	if err != nil {
		t.Fatal(err)
	}
	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		*calls = append(*calls, r.Method+" "+r.URL.Path)
		switch {
		case r.URL.Path == "/containers/mine/json":
			w.Write([]byte(`{"Id":"mineid","Config":{"Labels":{"managed-by":"gameportal"}}}`))
		case r.URL.Path == "/containers/frigate/json":
			w.Write([]byte(`{"Id":"frigateid","Config":{"Labels":{}}}`))
		case r.URL.Path == "/containers/create":
			var b map[string]any
			json.NewDecoder(r.Body).Decode(&b)
			hc := b["HostConfig"].(map[string]any)
			if b["Labels"].(map[string]any)["gameportal.helper"] == "probe" {
				if hc["NetworkMode"] != "host" || hc["CapDrop"].([]any)[0] != "ALL" {
					t.Errorf("probe helper not hardened: %v", hc)
				}
				w.WriteHeader(201)
				w.Write([]byte(`{"Id":"probeid"}`))
				return
			}
			if hc["Privileged"] != false || hc["CapDrop"].([]any)[0] != "ALL" || hc["SecurityOpt"].([]any)[0] != "no-new-privileges" {
				t.Errorf("hardening not forced: %v", hc)
			}
			if b["Labels"].(map[string]any)["managed-by"] != "gameportal" {
				t.Errorf("label missing")
			}
			w.WriteHeader(201)
			w.Write([]byte(`{"Id":"newid"}`))
		case strings.HasSuffix(r.URL.Path, "/logs") && strings.Contains(r.URL.Path, "probeid"):
			js := []byte("[{\"port\":16261,\"proto\":\"udp\"}]\n")
			hdr := []byte{1, 0, 0, 0, 0, 0, 0, byte(len(js))}
			w.Write(append(hdr, js...))
		default:
			w.WriteHeader(204)
		}
	})
	go http.Serve(l, mux)
	t.Cleanup(func() { l.Close(); os.Remove(sock) })
	return sock
}

func do(s *server, method, path, token, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	if token != "" {
		req.Header.Set("X-Portero-Token", token)
	}
	rr := httptest.NewRecorder()
	s.routes().ServeHTTP(rr, req)
	return rr
}

func TestWhitelistAndAuth(t *testing.T) {
	var calls []string
	s := &server{docker: newDockerClient(fakeDocker(t, &calls)), token: "0123456789abcdef", instancesFS: "/DATA/AppData/gameportal/instances"}

	if c := do(s, "GET", "/v1/containers", "", "").Code; c != 401 {
		t.Errorf("no token: got %d", c)
	}
	if c := do(s, "POST", "/v1/containers/frigate/stop", s.token, "").Code; c != 404 {
		t.Errorf("unmanaged container must be 404, got %d", c)
	}
	for _, c := range calls {
		if strings.Contains(c, "/stop") {
			t.Errorf("stop must never reach docker for unmanaged: %v", calls)
		}
	}
	if c := do(s, "POST", "/v1/containers/mine/start", s.token, "").Code; c != 200 {
		t.Errorf("managed start: got %d", c)
	}
	body := `{"instance_id":"pz1","image":"x/y:1","memory_mb":4096,"cpus":2,"ports":[{"host":16261,"container":16261,"proto":"udp"}],"volumes":[{"host":"/DATA/AppData/gameportal/instances/pz1/data","container":"/data"}]}`
	if c := do(s, "POST", "/v1/containers", s.token, body).Code; c != 201 {
		t.Errorf("create: got %d", c)
	}
	s.image = "gameportal-portero:latest"
	pr := do(s, "POST", "/v1/ports/probe", s.token, `{"ports":[{"port":16261,"proto":"udp"},{"port":16262,"proto":"udp"}]}`)
	if pr.Code != 200 || !strings.Contains(pr.Body.String(), `"port":16261`) {
		t.Errorf("probe: %d %s", pr.Code, pr.Body.String())
	}
	bad := strings.Replace(body, "instances/pz1/data", "instances/pz2/data", 1)
	if c := do(s, "POST", "/v1/containers", s.token, bad).Code; c != 400 {
		t.Errorf("foreign path must be 400, got %d", c)
	}
}
