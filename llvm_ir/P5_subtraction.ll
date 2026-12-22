; ModuleID = '/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P5_subtraction.c'
source_filename = "/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P5_subtraction.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-redhat-linux-gnu"

@.str = private unnamed_addr constant [17 x i8] c"Difference = %d\0A\00", align 1

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @subtract_values(i32 noundef %minuend, i32 noundef %subtrahend) #0 {
entry:
  %minuend.addr = alloca i32, align 4
  %subtrahend.addr = alloca i32, align 4
  %diff = alloca i32, align 4
  store i32 %minuend, ptr %minuend.addr, align 4
  store i32 %subtrahend, ptr %subtrahend.addr, align 4
  %0 = load i32, ptr %minuend.addr, align 4
  %1 = load i32, ptr %subtrahend.addr, align 4
  %sub = sub nsw i32 %0, %1
  store i32 %sub, ptr %diff, align 4
  %2 = load i32, ptr %diff, align 4
  ret i32 %2
}

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @main() #0 {
entry:
  %retval = alloca i32, align 4
  %first = alloca i32, align 4
  %second = alloca i32, align 4
  %difference = alloca i32, align 4
  store i32 0, ptr %retval, align 4
  store i32 25, ptr %first, align 4
  store i32 11, ptr %second, align 4
  %0 = load i32, ptr %first, align 4
  %1 = load i32, ptr %second, align 4
  %call = call i32 @subtract_values(i32 noundef %0, i32 noundef %1)
  store i32 %call, ptr %difference, align 4
  %2 = load i32, ptr %difference, align 4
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
