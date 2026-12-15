#include <Uefi.h>
#include <Library/UefiBootServicesTableLib.h>
#include <Library/DxeServicesTableLib.h>
#include <Library/BaseMemoryLib.h>
#include <Library/MemoryAllocationLib.h>
#include <Protocol/GraphicsOutput.h>
#define FB_ADDR 0xFE140000
#define FB_W 1080
#define FB_H 2436
STATIC EFI_GRAPHICS_OUTPUT_MODE_INFORMATION mInfo = {0, FB_W, FB_H, PixelRedGreenBlueReserved8BitPerColor, {0,0,0,0}, FB_W};
STATIC EFI_GRAPHICS_OUTPUT_PROTOCOL_MODE mMode = {1, 0, &mInfo, sizeof(mInfo), FB_ADDR, FB_W*FB_H*4};
STATIC EFI_STATUS EFIAPI QMode(IN EFI_GRAPHICS_OUTPUT_PROTOCOL *T, IN UINT32 M, OUT UINTN *S, OUT EFI_GRAPHICS_OUTPUT_MODE_INFORMATION **I) {
  if (M != 0 || S == NULL || I == NULL) return EFI_INVALID_PARAMETER;
  *I = AllocateCopyPool(sizeof(mInfo), &mInfo); *S = sizeof(mInfo); return *I ? EFI_SUCCESS : EFI_OUT_OF_RESOURCES;
}
STATIC EFI_STATUS EFIAPI SMode(IN EFI_GRAPHICS_OUTPUT_PROTOCOL *T, IN UINT32 M) { return M == 0 ? EFI_SUCCESS : EFI_UNSUPPORTED; }
STATIC EFI_STATUS EFIAPI Blt(IN EFI_GRAPHICS_OUTPUT_PROTOCOL *T, IN OUT EFI_GRAPHICS_OUTPUT_BLT_PIXEL *B, IN EFI_GRAPHICS_OUTPUT_BLT_OPERATION Op, IN UINTN SX, IN UINTN SY, IN UINTN DX, IN UINTN DY, IN UINTN W, IN UINTN H, IN UINTN D) {
  UINT32 *Fb = (UINT32 *)(UINTN)FB_ADDR; if (D == 0) D = W * 4;
  if (Op == EfiBltVideoFill) { UINT32 C = *(UINT32 *)B; for (UINTN y=0; y<H; y++) for (UINTN x=0; x<W; x++) Fb[(DY+y)*FB_W+DX+x] = C; }
  else if (Op == EfiBltBufferToVideo) { for (UINTN y=0; y<H; y++) CopyMem(&Fb[(DY+y)*FB_W+DX], (UINT8 *)B+(SY+y)*D+SX*4, W*4); }
  return EFI_SUCCESS;
}
STATIC EFI_GRAPHICS_OUTPUT_PROTOCOL mGop = {QMode, SMode, Blt, &mMode};
EFI_STATUS EFIAPI SimpleFbDxeInitialize(IN EFI_HANDLE Img, IN EFI_SYSTEM_TABLE *Sys) {
  gDS->AddMemorySpace(EfiGcdMemoryTypeMemoryMappedIo, FB_ADDR, 0x1E00000, EFI_MEMORY_UC | EFI_MEMORY_WC);
  gDS->SetMemorySpaceAttributes(FB_ADDR, 0x1E00000, EFI_MEMORY_WC);
  UINT32 *Fb = (UINT32 *)(UINTN)FB_ADDR; for (UINTN i=0; i<FB_W*FB_H; i++) Fb[i] = 0xFFD77800;
  return gBS->InstallMultipleProtocolInterfaces(&Img, &gEfiGraphicsOutputProtocolGuid, &mGop, NULL);
}
