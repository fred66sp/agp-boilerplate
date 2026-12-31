package main

import "testing"

func TestMessage(t *testing.T) {
	t.Parallel()

	if got, want := message(), "{{PROJECT_SLUG}}"; got != want {
		t.Errorf("message() = %q, want %q", got, want)
	}
}
