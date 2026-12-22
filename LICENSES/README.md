# LingoFuse (Python binding and HTTP Bridge)

LingoFuse Python binding, HTTP Bridge, and LingoFuse Pascal binding helpers used by this project are distributed under the MIT License.

- Vendored directory: `vendor/lingofuse/`
- Pascal binding files: `clients/pascal/lingofuse_helper.pas`, `clients/pascal/lingofuse_import.pas`
- License text: `LICENSES/lingofuse-MIT.txt`
- Native shared libraries (`LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, `mimalloc-redirect.dll`, `liblingofuse.so`) are not redistributed in this repository and must be obtained separately.

The mIMalloc library used by the Windows native runtime is distributed by its upstream under the MIT License; its binary is not included here.