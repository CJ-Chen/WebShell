# FileDoor 4.4 WebShell integration

This patch applies to a WebShell checkout that already has the FileDoor 4.3 integration and the DSH and WebShell Bot adapters. Apply it from that checkout.

```sh
git apply --check integrations/filedoor/filedoor-4.4-tool-catalog.patch
git apply integrations/filedoor/filedoor-4.4-tool-catalog.patch
```

The Bot adapter recognizes `unzip` for FileDoor connections with file-management permission. DSH uses the live `filedoor_info` response to tell when a FileDoor connection can run commands on the Windows sharing computer. The FileDoor service still enforces the grant and the device's available tools.

The FileDoor server and Windows client are distributed separately.
