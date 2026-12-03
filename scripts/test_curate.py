"""curate() 自检：沙箱跑 scripts/update.py 里的精简函数，不发网络请求。"""
import sys, types, os

sys.modules['requests'] = types.SimpleNamespace(exceptions=types.SimpleNamespace(
    Timeout=Exception, ConnectionError=Exception, HTTPError=Exception), get=lambda *a, **k: None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update  # noqa: E402

data = {
    "spider": "http://x.example/a.jpg;md5;deadbeef",
    "sites": [
        {"key": "jp", "name": "荐片", "api": "csp_Jianpian"},
        {"key": "bili", "name": "哔哩哔哩", "api": "csp_Bili"},
        {"key": "dead", "name": "死站", "api": "csp_DeadSpider"},   # jar 里没有 -> 剔除
        {"key": "web1", "name": "网页站", "api": "http://web.example"},  # web 不依赖 jar -> 保留
        {"key": "jp2", "name": "荐片", "api": "csp_Jianpian"},       # 同名 -> 剔除
    ],
    "lives": [{"name": "央视一套"}],
}

# 正常路径：jar 覆盖 2 个类
update.jar_spider_classes = lambda url: {"Jianpian", "Bili"}
out, dropped = update.curate(data)
assert [s["key"] for s in out["sites"]] == ["jp", "bili", "web1"], out["sites"]
assert len(dropped) == 2 and "csp_DeadSpider" in dropped[0] and "荐片" in dropped[1], dropped
assert out["lives"] == data["lives"] and len(data["sites"]) == 5  # lives 不动、原对象不改
# 无 name 的站不参与同名去重
out2, _ = update.curate({"spider": "", "sites": [
    {"key": "a", "api": "csp_Jianpian"}, {"key": "b", "api": "csp_Jianpian"}]})
assert [s["key"] for s in out2["sites"]] == ["a", "b"]
# fail-open：jar 下载失败（空集合）时一个都不剔
update.jar_spider_classes = lambda url: set()
out3, dropped3 = update.curate(data)
assert [s["key"] for s in out3["sites"]] == ["jp", "bili", "dead", "web1"] and len(dropped3) == 1
# 无 spider 字段：不剔除、只做同名去重
out4, _ = update.curate({"sites": data["sites"][:3]})
assert [s["key"] for s in out4["sites"]] == ["jp", "bili", "dead"]
print("curate 自检 OK: 5 站 -> 3（剔 1 未覆盖 csp + 1 同名），jar 失败/无 spider 时 fail-open")
