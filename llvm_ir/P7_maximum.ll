; ModuleID = '/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P7_maximum.c'
source_filename = "/run/media/rakshit-737/New Volume/YEAR 3/SEM 5/CD/clone_project/c_programs/P7_maximum.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-redhat-linux-gnu"

@.str = private unnamed_addr constant [14 x i8] c"Maximum = %d\0A\00", align 1

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @find_maximum(i32 noundef %first_val, i32 noundef %second_val) #0 {
entry:
  %first_val.addr = alloca i32, align 4
  %second_val.addr = alloca i32, align 4
  %max_val = alloca i32, align 4
  store i32 %first_val, ptr %first_val.addr, align 4
  store i32 %second_val, ptr %second_val.addr, align 4
  %0 = load i32, ptr %first_val.addr, align 4
  %1 = load i32, ptr %second_val.addr, align 4
  %cmp = icmp sgt i32 %0, %1
  br i1 %cmp, label %if.then, label %if.else

if.then:                                          ; preds = %entry
  %2 = load i32, ptr %first_val.addr, align 4
  store i32 %2, ptr %max_val, align 4
  br label %if.end

if.else:                                          ; preds = %entry
  %3 = load i32, ptr %second_val.addr, align 4
  store i32 %3, ptr %max_val, align 4
  br label %if.end

if.end:                                           ; preds = %if.else, %if.then
  %4 = load i32, ptr %max_val, align 4
  ret i32 %4
}

; Function Attrs: noinline nounwind uwtable
define dso_local i32 @main() #0 {
entry:
  %retval = alloca i32, align 4
  %a = alloca i32, align 4
  %b = alloca i32, align 4
  %largest = alloca i32, align 4
  store i32 0, ptr %retval, align 4
  store i32 19, ptr %a, align 4
  store i32 32, ptr %b, align 4
  %0 = load i32, ptr %a, align 4
  %1 = load i32, ptr %b, align 4
  %call = call i32 @find_maximum(i32 noundef %0, i32 noundef %1)
  store i32 %call, ptr %largest, align 4
  %2 = load i32, ptr %largest, align 4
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
