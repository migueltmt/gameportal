// Portero: the only component with access to docker.sock. It exposes a tiny,
// token-authenticated API that can only act on containers labelled
// managed-by=gameportal.
package main

import (
	"crypto/subtle"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

const (
	labelManaged  = "managed-by"
	valueManaged  = "gameportal"
	labelInstance = "gameportal.instance"
)

type server struct {
	docker      *dockerClient
	token       string
	instancesFS string // e.g. /DATA/AppData/gameportal/instances
	image       string // portero's own image, used for the host-network port probe helper
}

func env(k, def string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return def
}

func main() {
	if len(os.Args) == 3 && os.Args[1] == "probe" {
		runProbe(os.Args[2])
		return
	}
	token := os.Getenv("PORTERO_TOKEN")
	if len(token) < 16 {
		log.Fatal("PORTERO_TOKEN must be set (at least 16 characters)")
	}
	s := &server{
		docker:      newDockerClient(env("DOCKER_SOCKET", "/var/run/docker.sock")),
		token:       token,
		instancesFS: env("INSTANCES_DIR", "/DATA/AppData/gameportal/instances"),
		image:       os.Getenv("PORTERO_IMAGE"),
	}
	srv := &http.Server{
		Addr:              env("PORTERO_ADDR", ":8085"),
		Handler:           s.routes(),
		ReadHeaderTimeout: 10 * time.Second,
	}
	log.Printf("portero listening on %s", srv.Addr)
	log.Fatal(srv.ListenAndServe())
}

func (s *server) auth(next http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		got := r.Header.Get("X-Portero-Token")
		if subtle.ConstantTimeCompare([]byte(got), []byte(s.token)) != 1 {
			writeErr(w, http.StatusUnauthorized, "invalid or missing X-Portero-Token")
			return
		}
		next(w, r)
	}
}

func (s *server) routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, 200, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("GET /v1/containers", s.auth(s.list))
	mux.HandleFunc("POST /v1/containers", s.auth(s.create))
	mux.HandleFunc("GET /v1/containers/{id}", s.auth(s.inspect))
	mux.HandleFunc("DELETE /v1/containers/{id}", s.auth(s.remove))
	mux.HandleFunc("POST /v1/containers/{id}/start", s.auth(s.start))
	mux.HandleFunc("POST /v1/containers/{id}/stop", s.auth(s.stop))
	mux.HandleFunc("POST /v1/containers/{id}/resources", s.auth(s.resources))
	mux.HandleFunc("GET /v1/containers/{id}/logs", s.auth(s.logs))
	mux.HandleFunc("GET /v1/containers/{id}/stats", s.auth(s.stats))
	mux.HandleFunc("POST /v1/images/pull", s.auth(s.pull))
	mux.HandleFunc("POST /v1/ports/probe", s.auth(s.probe))
	return mux
}

func isManaged(labels map[string]string) bool {
	return labels[labelManaged] == valueManaged
}

func cleanID(id string) bool {
	if id == "" || len(id) > 80 {
		return false
	}
	return !strings.ContainsAny(id, "/?#% ")
}
