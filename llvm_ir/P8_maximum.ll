; ModuleID = '/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P8_maximum.c'
source_filename = "/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P8_maximum.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-redhat-linux-gnu"

@.str = private unnamed_addr constant [14 x i8] c"Largest = %d\0A\00", align 1

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @get_larger(i32 noundef %num_a, i32 noundef %num_b) #0 {
entry:
  %num_a.addr = alloca i32, align 4
  %num_b.addr = alloca i32, align 4
  %best = alloca i32, align 4
  store i32 %num_a, ptr %num_a.addr, align 4
  store i32 %num_b, ptr %num_b.addr, align 4
  %0 = load i32, ptr %num_a.addr, align 4
  store i32 %0, ptr %best, align 4
  %1 = load i32, ptr %num_b.addr, align 4
  %2 = load i32, ptr %best, align 4
  %cmp = icmp sgt i32 %1, %2
  br i1 %cmp, label %if.then, label %if.end

if.then:                                          ; preds = %entry
  %3 = load i32, ptr %num_b.addr, align 4
  store i32 %3, ptr %best, align 4
  br label %if.end

if.end:                                           ; preds = %if.then, %entry
  %4 = load i32, ptr %best, align 4
  ret i32 %4
}

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @main() #0 {
entry:
  %retval = alloca i32, align 4
  %p = alloca i32, align 4
  %q = alloca i32, align 4
  %highest = alloca i32, align 4
  store i32 0, ptr %retval, align 4
  store i32 45, ptr %p, align 4
  store i32 28, ptr %q, align 4
  %0 = load i32, ptr %p, align 4
  %1 = load i32, ptr %q, align 4
  %call = call i32 @get_larger(i32 noundef %0, i32 noundef %1)
  store i32 %call, ptr %highest, align 4
  %2 = load i32, ptr %highest, align 4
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
