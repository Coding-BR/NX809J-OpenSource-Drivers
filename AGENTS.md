# Project documentation

Whenever a driver passes a validation stage or a new source file is found, update the relevant Markdown in the same work session.

- Record source URL, revision, license, file hash and local path in the source record. Distinguish sources used from sources reviewed.
- Update the driver report, README and [driver validation log](docs/driver-validation-log.md). Refresh the device dashboard after physical validation using the read-only collector.
- Record exactly what passed, including limitations. Boot and identity do not establish full functional equivalence.
- Preserve original files. Obtain specific authorization before loading, removing or replacing modules or writing device partitions.
