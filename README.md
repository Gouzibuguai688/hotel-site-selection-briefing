# 一线城市酒店选址与可行性简报工具包 · tier1-hotel-dev-brief

面向**中国一线城市（北上广深）**酒店开发筛点的选址 / 可行性简报骨架：市场与区位、竞争与供给、流量与可达性、客源结构、品牌与产品匹配、可行性判断、待核实清单。从一线开发与商务拓展视角整理，覆盖市场调研、酒店定位、流量分析、客源结构分析与品牌匹配；用投融建管退全生命周期约束「推进 / 观望 / 放弃」，但**不是**投资研报，也**不是**财务模型。

**English (for reviewers):** A practical site-selection and feasibility briefing toolkit for hotel development screening in China’s first-tier cities (Beijing, Shanghai, Guangzhou, Shenzhen). It provides a reusable seven-module brief (market & location, competition & supply, traffic & access, guest-mix, brand/product fit, go/hold/kill judgment, open questions), fill-in markdown templates, one clearly labeled fictional example, and a small Python generator that turns YAML/JSON field notes into a draft brief without inventing market numbers. Informed by frontline hotel-chain development / BD practice across the investment–financing–construction–operations–exit lifecycle; shaped with Grok as a working screening tool—not a demo essay about AI.

---

## 这是给谁用的

- 酒店连锁 / 区域公司的**开发经理、拓展同事**，在北上广深做筛点、踏勘纪要与立项前简报  
- 需要把「现场感觉」收成可复核材料，再交给品牌方或内部讨论的人  
- 作者：王可望，新疆酒店连锁行业**开发经理**（市场调研、定位、流量与客源、品牌匹配、可行性与运营；贯穿投融建管退）。本工具包按一线城市选址语境写，方法来自一线开发现场与拓展实践，作者本人工作基地在新疆，**不假装常驻北上广深**。另运营属地酒店向自媒体「疆说酒店」（主持人设为小程）做获客；本仓库只放开发工具，不放账号链接。

若你筛点的是其他城市，可复用结构，但请自行标注城市层级，勿把「新一线」名单写成官方事实。

---

## 仓库里有什么

```
docs/methodology.md          工作法：一线城市场景、七模块、投融建管退约束、证据纪律
templates/                   可复用 Markdown 模板（分模块 + 完整稿）
examples/sample-brief.md     【示例】虚构占位数据，勿当真实案例
scripts/generate_brief.py    从 YAML/JSON 生成简报草稿（空字段 →「待填写」）
samples/sample-input.yaml    示例输入（虚构）
samples/sample-input.json    同上（无需 PyYAML）
```

---

## 怎么用（现场）

1. 出发前读 `docs/methodology.md`，用 `templates/07-待核实问题.md` 列出必须核实的问题。  
2. 踏勘后按 `templates/01`–`06` 填写；没有来源的数字一律写「待核实」。  
3. 汇总到 `templates/site-brief-full.md`，先写一页摘要里的三档结论：**建议推进 / 建议观望 / 建议放弃**。  
4. 需要从笔记快速出草稿时，用生成脚本（见下）。

---

## 怎么用（生成脚本）

依赖：Python 3.10+。YAML 输入需 `pip install -r requirements.txt`；JSON 输入无需第三方库。

```bash
# 用示例 JSON（零依赖）生成到 output/
python3 scripts/generate_brief.py \
  -i samples/sample-input.json \
  -o output/demo-brief.md

# 或 YAML
pip install -r requirements.txt
python3 scripts/generate_brief.py \
  -i samples/sample-input.yaml \
  -o output/demo-brief.md
```

脚本**只填充你提供的字段**；空值输出为「待填写」，不会编造 Occ / ADR、租金或竞品表现。

---

## 表述纪律（请遵守）

- 有来源才写定量；示例文件里的数字与酒店名均为虚构占位。  
- 结论必须带关键假设与风险；假设不成立时结论应可改为观望或放弃。  
- 一线城市常见约束（高地价/高租金、供给密、品牌密、地铁与接驳、客源结构多元）写入判断，但不编造「回报率」。  
- 本工具不提供投资建议，不替代法务、评估、报建与财务模型。

---

## 关于本工具的制作

本工具包在与 **Grok** 协作下整理成可公开的仓库形态（结构、一线城市工作法、模板与生成脚本），服务于真实的酒店开发筛点流程。欢迎按自己的品牌手册与尽调清单改模板。

---

## License

MIT — 见 `LICENSE`。
