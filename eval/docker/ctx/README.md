# codex 二进制放这里

镜像里要跑 codex 臂时，把两个文件放到这个目录再构建：

- `codex`，0.172.0 静态二进制
- `codex-code-mode-host`，codex 的伴随二进制；缺了它 codex 无法执行任何命令

这两个文件不随包分发（体积与许可原因），`docker/Dockerfile` 会检查它们是否存在：
放了就装进镜像，不放也能正常构建，只是 codex 臂不可用。`docker/README.md` 第 6 节
有完整说明。
