// Command {{PROJECT_SLUG}} is the entry point of {{PROJECT_NAME}}.
package main

import (
	"fmt"
	"os"
)

func main() {
	if _, err := fmt.Fprintln(os.Stdout, message()); err != nil {
		os.Exit(1)
	}
}

func message() string {
	return "{{PROJECT_SLUG}}"
}
