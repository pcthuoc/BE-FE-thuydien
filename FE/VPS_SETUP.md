# Hướng dẫn chạy trên VPS

## Bước 1: Copy code lên VPS

Từ máy Windows (WSL terminal):
```bash
# Cách 1: dùng scp
scp -r /mnt/d/job/thuydien_ver1/thuydien_ui user@IP_VPS:~/thuydien_ui

# Cách 2: dùng git (nếu đã push lên GitHub)
# Trên VPS: git clone https://github.com/your-repo/thuydien_ui
```

## Bước 2: SSH vào VPS và setup

```bash
ssh user@IP_VPS

cd ~/thuydien_ui
chmod +x setup-vps.sh
bash setup-vps.sh
```

## Bước 3: Chạy dev server

```bash
export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh"
cd ~/thuydien_ui
npm run dev
```

Truy cập: `http://IP_VPS:3000`

> Nếu firewall chặn port 3000, mở bằng:
> ```bash
> sudo ufw allow 3000
> ```

## Bước 4 (Tùy chọn): Giữ server chạy liên tục bằng PM2

```bash
npm install -g pm2
pm2 start npm --name "thuydien" -- run dev
pm2 save
pm2 startup
```

Sau đó chạy lệnh mà PM2 hướng dẫn để tự khởi động lại khi reboot.
