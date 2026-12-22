; ModuleID = '/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P6_subtraction.c'
source_filename = "/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P6_subtraction.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-redhat-linux-gnu"

@.str = private unnamed_addr constant [13 x i8] c"Output = %d\0A\00", align 1

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @find_difference(i32 noundef %left_operand, i32 noundef %right_operand) #0 {
entry:
  %left_operand.addr = alloca i32, align 4
  %right_operand.addr = alloca i32, align 4
  %result_val = alloca i32, align 4
  store i32 %left_operand, ptr %left_operand.addr, align 4
  store i32 %right_operand, ptr %right_operand.addr, align 4
  store i32 0, ptr %result_val, align 4
  %0 = load i32, ptr %left_operand.addr, align 4
  %1 = load i32, ptr %right_operand.addr, align 4
  %sub = sub nsw i32 %0, %1
  store i32 %sub, ptr %result_val, align 4
  %2 = load i32, ptr %result_val, align 4
  ret i32 %2
}

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @main() #0 {
entry:
  %retval = alloca i32, align 4
  %value_a = alloca i32, align 4
  %value_b = alloca i32, align 4
  %final_out = alloca i32, align 4
  store i32 0, ptr %retval, align 4
  store i32 40, ptr %value_a, align 4
  store i32 17, ptr %value_b, align 4
  store i32 0, ptr %final_out, align 4
  %0 = load i32, ptr %value_a, align 4
  %1 = load i32, ptr %value_b, align 4
  %call = call i32 @find_difference(i32 noundef %0, i32 noundef %1)
  store i32 %call, ptr %final_out, align 4
  %2 = load i32, ptr %final_out, align 4
  %call1 = call i32 (ptr, ...) @printf(ptr noundef @.str, i32 noundef %2)
  ret i32 0
}

declare dso_local i32 @printf(ptr noundef, ...) #1

attributes #0 = { noinline nounwind uwtable "frame-pointer"="all" "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }

!llvm.module.flags = !{!0, !1, !2}
!llvm.ident = !{!3}

!0 = !{i32 1, !"wchar_size", i32 4}
!1 = !{i32 7, !"uwtable", i32 2}
!2 = !{i32 7, !"frame-pointer", i32 2}
!3 = !{!"clang version 22.1.8 (Fedora 22.1.8-4.fc44)"}
