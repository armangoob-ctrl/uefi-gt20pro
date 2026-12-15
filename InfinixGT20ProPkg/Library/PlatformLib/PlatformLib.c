#include <Library/ArmPlatformLib.h>
#include <Library/BaseLib.h>
#include <Library/IoLib.h>
#include <Ppi/ArmMpCoreInfo.h>

#define MT6895_WDT_BASE        0x1C007000
#define MT6895_WDT_MODE        (MT6895_WDT_BASE + 0x00)
#define MT6895_WDT_RESTART     (MT6895_WDT_BASE + 0x08)

#define MT6895_WDT_MODE_KEY    0x22000000
#define MT6895_WDT_RESTART_KEY 0x00001971

STATIC ARM_CORE_INFO mCoreInfoTable[] = {
  { 0x0 }, { 0x1 }, { 0x2 }, { 0x3 },
  { 0x4 }, { 0x5 }, { 0x6 }, { 0x7 }
};

VOID DisableMtkWatchdog(VOID) {
  MmioWrite32(MT6895_WDT_RESTART, MT6895_WDT_RESTART_KEY);
  MmioWrite32(MT6895_WDT_MODE, MT6895_WDT_MODE_KEY);
}

RETURN_STATUS ArmPlatformInitialize (IN UINTN MpId) {
  DisableMtkWatchdog();
  return RETURN_SUCCESS;
}

VOID ArmPlatformInitializeSystemMemory (VOID) {
  DisableMtkWatchdog();
}

EFI_BOOT_MODE ArmPlatformGetBootMode (VOID) { return BOOT_WITH_FULL_CONFIGURATION; }

EFI_STATUS PrePeiCoreGetMpCoreInfo (OUT UINTN *CoreCount, OUT ARM_CORE_INFO **ArmCoreTable) {
  *CoreCount = sizeof(mCoreInfoTable) / sizeof(ARM_CORE_INFO);
  *ArmCoreTable = mCoreInfoTable;
  return EFI_SUCCESS;
}

STATIC ARM_MP_CORE_INFO_PPI mMpCoreInfoPpi = { PrePeiCoreGetMpCoreInfo };
STATIC EFI_PEI_PPI_DESCRIPTOR gPlatformPpiTable[] = {
  { EFI_PEI_PPI_DESCRIPTOR_PPI, &gArmMpCoreInfoPpiGuid, &mMpCoreInfoPpi }
};

VOID ArmPlatformGetPlatformPpiList (OUT UINTN *PpiListSize, OUT EFI_PEI_PPI_DESCRIPTOR **PpiList) {
  *PpiListSize = sizeof(gPlatformPpiTable);
  *PpiList = gPlatformPpiTable;
}
