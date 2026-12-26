// 最小的 dxc 命令列：dxc_min <入口> <profile> <URP 原始碼> <shader 資料夾> [SPIR-V 輸出檔]，HLSL 從標準輸入讀，錯誤印到標準輸出
#include "WinAdapter.h"
#include "dxcapi.h"
#include <cstdio>
#include <fstream>
#include <iterator>
#include <string>
using std::string;
using std::wstring;
static wstring W(const string &s) { return wstring(s.begin(), s.end()); }
static bool read(const string &p, string &out)
{
    std::ifstream f(p, std::ios::binary);
    if (!f) return false;
    out.assign(std::istreambuf_iterator<char>(f), {});
    if (out.compare(0, 3, "\xEF\xBB\xBF") == 0) out.erase(0, 3);
    return true;
}
struct Includes : IDxcIncludeHandler
{
    IDxcUtils *utils; string root, dir;
    HRESULT QueryInterface(REFIID, void **) override { return E_NOINTERFACE; }
    ULONG AddRef() override { return 1; }
    ULONG Release() override { return 1; }
    HRESULT LoadSource(LPCWSTR name, IDxcBlob **blob) override
    {
        wstring w(name); string n(w.begin(), w.end()), text;
        for (char &c : n) if (c == '\\') c = '/';
        size_t i = n.find("Packages/");
        string path = i != string::npos ? root + "/" + n.substr(i) : dir + "/" + n;
        if (!read(path, text) && !read(n, text)) return E_FAIL;
        IDxcBlobEncoding *b = nullptr;
        HRESULT r = utils->CreateBlob(text.data(), text.size(), DXC_CP_UTF8, &b);
        *blob = b;
        return r;
    }
};
int main(int n, char **a)
{
    string src(std::istreambuf_iterator<char>(*new std::ifstream("/dev/stdin")), {});
    IDxcUtils *utils; IDxcCompiler3 *compiler;
    DxcCreateInstance(CLSID_DxcUtils, IID_PPV_ARGS(&utils));
    DxcCreateInstance(CLSID_DxcCompiler, IID_PPV_ARGS(&compiler));
    Includes inc; inc.utils = utils; inc.root = a[3]; inc.dir = a[4];
    wstring entry = W(a[1]), profile = W(a[2]);
    LPCWSTR args[] = {L"-E", entry.c_str(), L"-T", profile.c_str(), L"-spirv", L"-fspv-target-env=vulkan1.1", L"-HV", L"2018", L"-Wno-everything", n > 5 ? L"-O3" : L"-O0"};
    DxcBuffer buffer{src.data(), src.size(), DXC_CP_UTF8};
    IDxcResult *result;
    compiler->Compile(&buffer, args, 10, &inc, IID_PPV_ARGS(&result));
    HRESULT status; result->GetStatus(&status);
    IDxcBlobUtf8 *err = nullptr;
    result->GetOutput(DXC_OUT_ERRORS, IID_PPV_ARGS(&err), nullptr);
    if (err && err->GetStringLength()) fputs(err->GetStringPointer(), stdout);
    if (n > 5 && !FAILED(status))
    {
        IDxcBlob *code = nullptr;
        result->GetOutput(DXC_OUT_OBJECT, IID_PPV_ARGS(&code), nullptr);
        std::ofstream(a[5], std::ios::binary).write((const char *)code->GetBufferPointer(), code->GetBufferSize());
    }
    return FAILED(status);
}
