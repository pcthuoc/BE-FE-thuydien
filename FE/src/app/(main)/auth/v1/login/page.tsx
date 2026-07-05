import { Zap } from "lucide-react";

import { LoginForm } from "../../_components/login-form";

export default function LoginV1() {
  return (
    <div className="flex h-dvh">
      <div className="hidden bg-primary lg:flex lg:w-1/3 lg:flex-col lg:items-center lg:justify-center lg:p-12 lg:text-center">
        <div className="space-y-6">
          <Zap className="mx-auto size-14 text-primary-foreground" />
          <div className="space-y-2">
            <h1 className="font-semibold text-3xl text-primary-foreground">Thủy điện Nậm Xây Luông 3</h1>
            <p className="text-primary-foreground/70 text-base">Hệ thống quản lý vận hành</p>
          </div>
        </div>
      </div>

      <div className="flex w-full items-center justify-center bg-background p-8 lg:w-2/3">
        <div className="w-full max-w-sm space-y-8">
          <div className="space-y-1 text-center">
            <h2 className="font-semibold text-2xl tracking-tight">Đăng nhập</h2>
            <p className="text-muted-foreground text-sm">Nhập tài khoản và mật khẩu để tiếp tục</p>
          </div>
          <LoginForm />
        </div>
      </div>
    </div>
  );
}

