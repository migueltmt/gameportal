package main

import "testing"

func TestValidateHostPath(t *testing.T) {
	base := "/DATA/AppData/gameportal/instances"
	good := []string{base + "/pz1/data", base + "/pz1"}
	for _, p := range good {
		if _, err := validateHostPath(base, "pz1", p); err != nil {
			t.Errorf("expected ok for %s: %v", p, err)
		}
	}
	bad := []string{
		"relative/path",
		base + "/pz1/../pz2/data",
		base + "/pz2/data",
		base + "/pz1evil/data",
		"/etc",
		"/var/run/docker.sock",
		base,
	}
	for _, p := range bad {
		if _, err := validateHostPath(base, "pz1", p); err == nil {
			t.Errorf("expected rejection for %s", p)
		}
	}
}

func TestInstanceID(t *testing.T) {
	for _, id := range []string{"pz1", "mc-java_2"} {
		if validInstanceID(id) != nil {
			t.Errorf("want ok %s", id)
		}
	}
	for _, id := range []string{"", "../x", "A", "a b", "-x"} {
		if validInstanceID(id) == nil {
			t.Errorf("want reject %q", id)
		}
	}
}

func TestContainerPath(t *testing.T) {
	for _, p := range []string{"/data", "/home/steam/Zomboid"} {
		if _, err := validateContainerPath(p); err != nil {
			t.Errorf("want ok %s", p)
		}
	}
	for _, p := range []string{"data", "/", "/etc", "/a/../b", "/proc"} {
		if _, err := validateContainerPath(p); err == nil {
			t.Errorf("want reject %s", p)
		}
	}
}
