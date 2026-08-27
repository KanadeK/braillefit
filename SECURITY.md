# Security policy

## Supported versions

The latest v0.1.x release receives security fixes.

## Reporting

Use GitHub's private vulnerability reporting form for sensitive findings: https://github.com/KanadeK/braillefit/security/advisories/new

For non-sensitive correctness issues, use the public issue tracker. Do not include private BRF contents, credentials, or personal data in a report.

BrailleFit runs locally, has no runtime dependencies or network access, and treats BRF/profile/report paths as untrusted boundaries. Its reports still contain the input file name and user-supplied profile names, so review those names before sharing a report publicly.
