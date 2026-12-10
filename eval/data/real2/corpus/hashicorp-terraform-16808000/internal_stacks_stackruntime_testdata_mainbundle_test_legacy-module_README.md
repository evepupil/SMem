---
name: internal/stacks/stackruntime/testdata/mainbundle/test/legacy-module/README
description: internal/stacks/stackruntime/testdata/mainbundle/test/legacy-module/README
type: project
---

# legacy-module

This "legacy module" is so named because it lacks a `required_providers` block
in its configuration. This means that all provider information must be deduced
from the calling stack components.
