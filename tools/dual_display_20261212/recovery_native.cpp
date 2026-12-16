// Actual combined supervisor's reap path; inert children, no capture/service I/O.
#define SUPRA_REAP_TEST_ENTRY resident_reap_cases
#include "../../tests/test_fault_retention.cpp"
#undef SUPRA_REAP_TEST_ENTRY
int main(){setvbuf(stdout,0,_IONBF,0);puts("DUAL_RECOVERY_BEGIN");int r=resident_reap_cases();printf("DUAL_RECOVERY_END passed=%u\n",r==0);return r;}
