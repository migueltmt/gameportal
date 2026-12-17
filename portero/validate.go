package main

import (
	"errors"
	"fmt"
	"path/filepath"
	"regexp"
	"strings"
)

var instanceIDRe = regexp.MustCompile(`^[a-z0-9][a-z0-9_-]{0,47}$`)

var envKeyRe = regexp.MustCompile(`^[A-Za-z_][A-Za-z0-9_]*$`)

// validInstanceID checks that the instance id is a safe slug.
func validInstanceID(id string) error {
	if !instanceIDRe.MatchString(id) {
		return fmt.Errorf("invalid instance_id %q (lowercase letters, digits, - and _, max 48)", id)
	}
	return nil
}

// validateHostPath enforces that a host path lives strictly inside
// <base>/<instanceID>/ . It blocks "..", relative paths and symlinks that
// escape the instance directory (when the path is visible to the portero).
func validateHostPath(base, instanceID, p string) (string, error) {
	if !filepath.IsAbs(p) {
		return "", errors.New("host path must be absolute")
	}
	if strings.Contains(p, "..") {
		return "", errors.New("host path must not contain '..'")
	}
	clean, err := filepath.Abs(filepath.Clean(p))
	if err != nil {
		return "", err
	}
	root := filepath.Join(filepath.Clean(base), instanceID)
	if clean != root && !strings.HasPrefix(clean, root+string(filepath.Separator)) {
		return "", fmt.Errorf("host path %q is outside %s/", clean, root)
	}
	// Resolve symlinks if the path (or its nearest existing parent) is visible here.
	probe := clean
	for probe != root && probe != "/" && probe != "." {
		if resolved, err := filepath.EvalSymlinks(probe); err == nil {
			realRoot := root
			if rr, err := filepath.EvalSymlinks(root); err == nil {
				realRoot = rr
			}
			if resolved != realRoot && !strings.HasPrefix(resolved, realRoot+string(filepath.Separator)) {
				return "", fmt.Errorf("host path %q resolves outside the instance directory", clean)
			}
			break
		}
		probe = filepath.Dir(probe)
	}
	return clean, nil
}

func validateContainerPath(p string) (string, error) {
	if !strings.HasPrefix(p, "/") || strings.Contains(p, "..") {
		return "", fmt.Errorf("invalid container path %q", p)
	}
	c := filepath.ToSlash(filepath.Clean(p))
	switch c {
	case "/", "/proc", "/sys", "/dev", "/etc", "/var/run", "/run":
		return "", fmt.Errorf("container path %q is not allowed", c)
	}
	return c, nil
}
