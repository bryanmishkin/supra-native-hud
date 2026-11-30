// Separate link unit, no LTO. Preserve unresolved import coverage for static
// inspection without permitting execution of any vehicle I/O entry point.
#ifndef SUPRA_BUILD_AUDIT_ONLY
#error This gate is for audit-only builds
#endif
bool supraAuditArtifactAllowsLive(){return false;}
