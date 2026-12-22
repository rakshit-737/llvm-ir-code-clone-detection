; ModuleID = '/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P4_multiplication.c'
source_filename = "/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P4_multiplication.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-redhat-linux-gnu"

@.str = private unnamed_addr constant [13 x i8] c"Result = %d\0A\00", align 1

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @compute_product(i32 noundef %lhs, i32 noundef %rhs) #0 {
entry:
  %lhs.addr = alloca i32, align 4
  %rhs.addr = alloca i32, align 4
  %total_prod = alloca i32, align 4
  store i32 %lhs, ptr %lhs.addr, align 4
  store i32 %rhs, ptr %rhs.addr, align 4
  %0 = load i32, ptr %rhs.addr, align 4
  %1 = load i32, ptr %lhs.addr, align 4
  %mul = mul nsw i32 %0, %1
  store i32 %mul, ptr %total_prod, align 4
  %2 = load i32, ptr %total_prod, align 4
  ret i32 %2
}

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @main() #0 {
entry:
  %retval = alloca i32, align 4
  %alpha = alloca i32, align 4
  %beta = alloca i32, align 4
  %output = alloca i32, align 4
  store i32 0, ptr %retval, align 4
  store i32 12, ptr %alpha, align 4
  store i32 5, ptr %beta, align 4
  %0 = load i32, ptr %alpha, align 4
  %1 = load i32, ptr %beta, align 4
  %call = call i32 @compute_product(i32 noundef %0, i32 noundef %1)
  store i32 %call, ptr %output, align 4
  %2 = load i32, ptr %output, align 4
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
