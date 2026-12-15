#include <AsmMacroLib.h>
#include <Library/ArmLib.h>
ASM_FUNC(ArmPlatformPeiBootAction)
  ret
ASM_FUNC(ArmPlatformIsPrimaryCore)
  mov x0, #1
  ret
ASM_FUNC(ArmPlatformGetPrimaryCoreMpId)
  mov x0, #0
  ret
ASM_FUNC(ArmPlatformGetCorePosition)
  and x1, x0, #ARM_CORE_MASK
  and x0, x0, #ARM_CLUSTER_MASK
  add x0, x1, x0, LSR #6
  ret
