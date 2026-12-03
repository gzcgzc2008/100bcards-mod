# -*- coding: utf-8 -*-
"""
Reproducible patcher for 100bcards.com -> standalone offline 百连魔改版 index.html.
Reads original.html in the same directory, asserts every anchor exists uniquely,
applies patches, and writes index.html.
"""

from pathlib import Path
import re
import sys


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise AssertionError(f"[{label}] expected 1 match, got {count}")
    return text.replace(old, new, 1)


MOD_CSS = r"""
/* ===== 100bcards 百连魔改版 UI ===== */
#modFab{
  position:fixed;top:max(10px,env(safe-area-inset-top));right:12px;z-index:900;
  display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 12px;
  border-radius:999px;border:1px solid rgba(220,189,132,.48);
  background:linear-gradient(180deg,rgba(32,26,48,.92),rgba(14,12,24,.95));
  color:#f6e6bd;font-size:12px;font-weight:700;letter-spacing:.03em;
  box-shadow:0 6px 20px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.12);
  cursor:pointer;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
  transition:transform .12s,border-color .15s,box-shadow .15s;
}
#modFab:hover{border-color:#f6e6bd;transform:translateY(-1px)}
#modFab:active{transform:scale(.97)}

.mod-quick-bar{
  display:flex;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap;
  margin:8px auto 2px;padding:0 10px;position:relative;z-index:8;
}
.mod-qbtn,.mod-mbtn,.mod-btn{
  appearance:none;border-radius:999px;border:1px solid rgba(220,189,132,.42);
  background:linear-gradient(180deg,rgba(38,31,56,.94),rgba(19,16,30,.96));
  color:#f2eadb;font-size:12px;font-weight:700;padding:7px 14px;cursor:pointer;
  box-shadow:0 4px 12px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.1);
  transition:transform .12s,filter .15s,border-color .15s;
}
.mod-qbtn.gold,.mod-mbtn.gold,.mod-btn.gold{
  background:linear-gradient(180deg,#f6e6bd,#d4a95e);color:#1d140a;
  border-color:#fff2c9;box-shadow:0 4px 16px rgba(212,169,94,.38);
}
.mod-qbtn:hover,.mod-mbtn:hover,.mod-btn:hover{filter:brightness(1.08);transform:translateY(-1px)}
.mod-qbtn:disabled,.mod-mbtn:disabled,.mod-btn:disabled{opacity:.55;cursor:not-allowed;transform:none}

.mod-market-tools{display:flex;align-items:center;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.mod-mbtn{padding:5px 10px;font-size:11px}

.mod-modal[hidden]{display:none!important}
.mod-modal{
  position:fixed;inset:0;z-index:1100;background:rgba(5,5,11,.78);
  backdrop-filter:blur(7px);-webkit-backdrop-filter:blur(7px);
  display:flex;align-items:center;justify-content:center;padding:14px;
}
.mod-dialog{
  width:min(760px,100%);max-height:min(88vh,860px);display:flex;flex-direction:column;
  background:linear-gradient(180deg,#161322,#0d0b15);color:#f2eadb;
  border:1px solid rgba(220,189,132,.35);border-radius:18px;
  box-shadow:0 24px 60px rgba(0,0,0,.72);overflow:hidden;
}
.mod-dialog.wide{width:min(980px,100%)}
.mod-head{
  display:flex;align-items:center;justify-content:space-between;gap:12px;
  padding:14px 18px;border-bottom:1px solid rgba(255,255,255,.09);
  background:rgba(255,255,255,.02);
}
.mod-head h3{margin:0;font-size:16px;font-weight:800;color:#f6e6bd;letter-spacing:.03em}
.mod-close{
  width:32px;height:32px;border-radius:50%;border:1px solid rgba(255,255,255,.16);
  background:rgba(255,255,255,.06);color:#f2eadb;font-size:18px;line-height:1;
  cursor:pointer;display:inline-flex;align-items:center;justify-content:center;
}
.mod-body{padding:16px 18px;overflow:auto;display:flex;flex-direction:column;gap:14px}
.mod-sec{
  background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.08);
  border-radius:14px;padding:13px 14px;display:flex;flex-direction:column;gap:10px;
}
.mod-sec-title{
  font-size:13px;font-weight:800;color:#dcbd84;display:flex;
  align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;
}
.mod-switch-row{
  display:flex;align-items:center;justify-content:space-between;gap:12px;
  font-size:13px;cursor:pointer;user-select:none;
}
.mod-switch-row input[type=checkbox]{width:18px;height:18px;accent-color:#dcbd84;cursor:pointer}
.mod-presets{display:flex;gap:6px;flex-wrap:wrap}
.mod-chip{
  border-radius:999px;border:1px solid rgba(255,255,255,.15);
  background:rgba(255,255,255,.06);color:#f2eadb;font-size:12px;
  padding:5px 11px;cursor:pointer;font-weight:600;
}
.mod-chip:hover{border-color:#dcbd84;color:#f6e6bd}
.mod-chip.active{background:rgba(220,189,132,.22);border-color:#f6e6bd;color:#f6e6bd}

.mod-odds-list{display:flex;flex-direction:column;gap:8px}
.mod-odds-row{
  display:grid;grid-template-columns:56px 1fr 78px 66px;align-items:center;gap:10px;
}
.mod-tier-tag{
  display:inline-flex;align-items:center;justify-content:center;height:24px;
  border-radius:6px;font-size:12px;font-weight:800;letter-spacing:.04em;
}
.mod-tier-N{background:#343844;color:#e4e8f0}
.mod-tier-R{background:#1d4590;color:#d7e8ff}
.mod-tier-SR{background:#52289e;color:#f1e4ff}
.mod-tier-SSR{background:#a8660a;color:#fff1cc}
.mod-tier-UR{background:linear-gradient(90deg,#ff3d7f,#ff9f0a,#18c98f,#2f9bff,#a855f7);color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.6)}

.mod-odds-row input[type=range]{width:100%;accent-color:#dcbd84;cursor:pointer}
.mod-num{
  width:100%;padding:5px 7px;border-radius:8px;border:1px solid rgba(255,255,255,.18);
  background:#090810;color:#f2eadb;font-size:12px;text-align:right;font-variant-numeric:tabular-nums;
}
.mod-pct{font-size:12px;color:#dcbd84;text-align:right;font-variant-numeric:tabular-nums;font-weight:700}

.mod-row-inline{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.mod-select{
  flex:1;min-width:170px;padding:7px 10px;border-radius:10px;
  border:1px solid rgba(255,255,255,.18);background:#090810;color:#f2eadb;font-size:13px;
}
.mod-hint{margin:0;font-size:12px;color:#9b95ab;line-height:1.45}

/* 百连结果弹窗 */
.mod-summary-bar{
  display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;
  padding:10px 12px;border-radius:12px;background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.08);font-size:12px;
}
.mod-stat-pills{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.mod-pill{
  display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border-radius:999px;
  background:rgba(255,255,255,.07);font-weight:700;font-variant-numeric:tabular-nums;
}
.mod-filter-bar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.mod-result-grid{
  display:grid;grid-template-columns:repeat(auto-fill,minmax(168px,1fr));gap:9px;
}
.mod-card-item{
  text-align:left;padding:10px 11px;border-radius:12px;cursor:pointer;
  background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.1);
  color:#f2eadb;display:flex;flex-direction:column;gap:5px;position:relative;
  transition:transform .1s,border-color .15s,background .15s;
}
.mod-card-item:hover{transform:translateY(-2px);background:rgba(255,255,255,.07)}
.mod-card-item.t-N{border-color:rgba(169,182,204,.24)}
.mod-card-item.t-R{border-color:rgba(74,134,230,.55);background:rgba(29,69,144,.16)}
.mod-card-item.t-SR{border-color:rgba(156,108,240,.65);background:rgba(79,39,150,.2)}
.mod-card-item.t-SSR{border-color:rgba(255,179,71,.78);background:rgba(168,108,13,.22)}
.mod-card-item.t-UR{
  border-color:rgba(255,159,10,.9);
  background:linear-gradient(135deg,rgba(255,61,127,.22),rgba(24,201,143,.15),rgba(168,85,247,.22));
  box-shadow:0 0 18px rgba(255,180,70,.22);
}
.mod-card-top{display:flex;align-items:center;justify-content:space-between;gap:6px}
.mod-card-name{font-size:13px;font-weight:800;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mod-card-meta{font-size:11px;color:#b8b2c6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mod-new-badge{
  font-size:10px;font-weight:800;padding:1px 5px;border-radius:4px;
  background:#22c55e;color:#052e16;letter-spacing:.04em;
}
.mod-foot{
  display:flex;align-items:center;justify-content:flex-end;gap:8px;flex-wrap:wrap;
  padding:12px 18px;border-top:1px solid rgba(255,255,255,.09);background:rgba(255,255,255,.02);
}
#modToast{
  position:fixed;left:50%;bottom:84px;transform:translateX(-50%) translateY(10px);
  z-index:1300;padding:9px 16px;border-radius:999px;
  background:rgba(18,15,28,.95);border:1px solid rgba(220,189,132,.55);
  color:#f6e6bd;font-size:13px;font-weight:700;pointer-events:none;
  opacity:0;transition:opacity .2s,transform .2s;box-shadow:0 10px 28px rgba(0,0,0,.55);
}
#modToast.show{opacity:1;transform:translateX(-50%) translateY(0)}

body.mod-low-power .mod-modal,body.mod-low-power #modFab{backdrop-filter:none;-webkit-backdrop-filter:none}
body.mod-low-power .mini-sway,body.mod-low-power .orbit,body.mod-low-power .halo,
body.mod-low-power .twinkles,body.mod-low-power .ur-motes{animation:none!important}
.mod-progress-track{width:100%;height:12px;border-radius:999px;background:rgba(255,255,255,.08);overflow:hidden;border:1px solid rgba(220,189,132,.3)}
.mod-progress-fill{height:100%;width:0%;background:linear-gradient(90deg,#d4a95e,#f6e6bd);transition:width .08s linear}
.mod-load-more-wrap{grid-column:1/-1;display:flex;justify-content:center;padding:8px 0 4px}

.mod-binder-search{
  display:flex;align-items:center;gap:6px;flex-wrap:wrap;
  width:100%;max-width:560px;margin:0 auto 10px;
}
.mod-search-input{
  flex:1;min-width:180px;padding:8px 12px;border-radius:10px;
  border:1px solid rgba(220,189,132,.35);background:#090810;color:#f2eadb;
  font-size:13px;outline:none;
}
.mod-search-input:focus{border-color:#f6e6bd;box-shadow:0 0 0 2px rgba(220,189,132,.18)}
.mod-hlist{display:flex;flex-direction:column;gap:8px}
.mod-hrow{
  display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;
  padding:10px 12px;border-radius:12px;background:rgba(255,255,255,.035);
  border:1px solid rgba(255,255,255,.09);transition:border-color .15s,background .15s;
}
.mod-hrow:hover{border-color:rgba(220,189,132,.45);background:rgba(255,255,255,.06)}
.mod-hrow-main{display:flex;align-items:center;gap:10px;min-width:0;flex:1}
.mod-hrow-info{display:flex;flex-direction:column;gap:3px;min-width:0;flex:1}
.mod-hrow-title{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:14px;font-weight:800;color:#f6e6bd}
.mod-hrow-sub{font-size:12px;color:#b8b2c6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mod-hrow-actions{display:flex;align-items:center;gap:6px;flex:none}
.mod-owned-tag{
  font-size:10px;font-weight:800;padding:2px 6px;border-radius:5px;
  background:rgba(34,197,94,.2);color:#4ade80;border:1px solid rgba(34,197,94,.4);
}
.mod-rank-num{
  width:36px;text-align:center;font-size:14px;font-weight:900;color:#dcbd84;
  flex:none;font-variant-numeric:tabular-nums;
}
.mod-rank-num.top1{color:#ffd700;font-size:16px}
.mod-rank-num.top2{color:#e2e8f0;font-size:15px}
.mod-rank-num.top3{color:#f59e0b;font-size:15px}
.mod-rank-metric{
  font-size:12px;font-weight:800;color:#f6e6bd;padding:3px 9px;border-radius:999px;
  background:rgba(220,189,132,.14);border:1px solid rgba(220,189,132,.32);
  white-space:nowrap;
}
.mod-scope-tabs{display:flex;gap:6px;flex-wrap:wrap}

@media(max-width:520px){
  .mod-odds-row{grid-template-columns:46px 1fr 64px 58px;gap:6px}
  .mod-result-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  #modFab{top:8px;right:8px;height:30px;padding:0 10px;font-size:11px}
}
"""

MOD_BODY_HTML = r"""
<button type="button" id="modFab" title="打开魔改控制台">⚙ 魔改面板</button>

<div class="mod-modal" id="modPanelModal" hidden role="dialog" aria-modal="true" aria-labelledby="modPanelTitle">
  <div class="mod-dialog">
    <div class="mod-head">
      <h3 id="modPanelTitle">⚙ 1000亿分之一 · 魔改控制台</h3>
      <button type="button" class="mod-close" id="modPanelClose" aria-label="关闭">×</button>
    </div>
    <div class="mod-body">
      <div class="mod-sec">
        <div class="mod-sec-title">
          <span>1. 抽卡概率调节（N / R / SR / SSR / UR）</span>
          <button type="button" class="mod-chip" id="modNormBtn">归一化到 100%</button>
        </div>
        <label class="mod-switch-row">
          <span>启用自定义概率（关闭则按等级原版概率）</span>
          <input type="checkbox" id="modCustomOddsChk">
        </label>
        <label class="mod-switch-row">
          <span>覆盖所有卡包（含稀有/黄金/地区/名人包）</span>
          <input type="checkbox" id="modOverrideAllChk">
        </label>
        <div class="mod-presets" id="modPresetRow">
          <button type="button" class="mod-chip" data-preset="vanilla100">原版百级</button>
          <button type="button" class="mod-chip" data-preset="lucky">欧皇爽玩</button>
          <button type="button" class="mod-chip" data-preset="gold">金光闪闪</button>
          <button type="button" class="mod-chip" data-preset="allur">全员 UR</button>
        </div>
        <div class="mod-odds-list" id="modOddsList"></div>
        <p class="mod-hint">提示：权重按比例自动归一化；例如设 UR=100、其余=0 即可 100% 必出 UR。点击主界面等级旁「i」也会同步显示当前概率。</p>
      </div>

      <div class="mod-sec">
        <div class="mod-sec-title"><span>2. 无限卡包 &amp; 市场免冷却</span></div>
        <label class="mod-switch-row">
          <span>无限卡包 &amp; 市场免冷却（开包不消耗、市场无限领）</span>
          <input type="checkbox" id="modInfiniteChk">
        </label>
        <div class="mod-row-inline">
          <select class="mod-select" id="modPackSelect" aria-label="选择卡包类型"></select>
          <button type="button" class="mod-btn gold" id="modEquipPackBtn">切换并装备</button>
        </div>
        <div class="mod-row-inline">
          <button type="button" class="mod-btn" id="modPanelRefreshMarket">立即刷新市场货架</button>
          <button type="button" class="mod-btn" id="modPanelClaimAll">一键领全种类卡包</button>
        </div>
      </div>

      <div class="mod-sec">
        <div class="mod-sec-title"><span>3. 一键连抽（跳过动画直出结算汇总，单次最高 10000 抽）</span></div>
        <div class="mod-row-inline">
          <button type="button" class="mod-btn" id="modPanelPull10">十连抽</button>
          <button type="button" class="mod-btn" id="modPanelPull100">百连抽</button>
          <button type="button" class="mod-btn" id="modPanelPull1000">千连抽</button>
          <button type="button" class="mod-btn gold" id="modPanelPull10000">一键万连</button>
        </div>
        <div class="mod-row-inline">
          <input type="number" class="mod-num" id="modCustomCount" min="1" max="10000" value="100" style="width:96px" aria-label="自定义连抽次数">
          <button type="button" class="mod-btn" id="modPanelPullN">按自定义次数连抽</button>
        </div>
        <p class="mod-hint">注：连抽支持基础包、稀有包、黄金包、名人包、国家/时代包；前世/同名包需输入姓名，请单抽。大批量抽取时支持随时中止并立即结算。</p>
      </div>

      <div class="mod-sec">
        <div class="mod-sec-title"><span>4. 性能与存档优化</span></div>
        <label class="mod-switch-row">
          <span>低耗省电模式（待机暂停 3D 渲染、关闭模糊与粒子特效，显著降 CPU/GPU 占用）</span>
          <input type="checkbox" id="modLowPowerChk">
        </label>
        <div class="mod-row-inline" style="justify-content:space-between">
          <span class="mod-hint" id="modSaveStats">本地存档占用：计算中...</span>
          <button type="button" class="mod-btn" id="modSlimSaveBtn">清理 N / R 卡片瘦身存档</button>
        </div>
        <p class="mod-hint">提示：瘦身会保留全部 SR / SSR / UR 卡片及已收藏卡片，仅移除未收藏的普通 N / R 卡以防止本地存储爆满。</p>
      </div>
    </div>
    <div class="mod-foot" style="justify-content:space-between">
      <div class="mod-row-inline">
        <button type="button" class="mod-btn" id="modPanelOpenSearch">🔍 查全库名人</button>
        <button type="button" class="mod-btn" id="modPanelOpenRank">🏆 能力排行榜</button>
      </div>
      <button type="button" class="mod-btn" id="modPanelDone">完成</button>
    </div>
  </div>
</div>

<div class="mod-modal" id="modSearchModal" hidden role="dialog" aria-modal="true" aria-labelledby="modSearchTitle">
  <div class="mod-dialog wide">
    <div class="mod-head">
      <h3 id="modSearchTitle">🔍 全库历史人物搜索</h3>
      <button type="button" class="mod-close" id="modSearchClose" aria-label="关闭">×</button>
    </div>
    <div class="mod-body">
      <div class="mod-row-inline">
        <input type="search" id="modGlobalSearchInput" class="mod-search-input" placeholder="输入中/英文姓名、职业、国家，如：科比、爱因斯坦、篮球、Newton..." autocomplete="off">
      </div>
      <div class="mod-filter-bar">
        <div class="mod-presets" id="modSearchFilterRow">
          <button type="button" class="mod-chip active" data-sfilter="ALL">全部可抽名人</button>
          <button type="button" class="mod-chip" data-sfilter="UNOWNED">仅未收录</button>
          <button type="button" class="mod-chip" data-sfilter="OWNED">仅已收录</button>
        </div>
        <span class="mod-hint" id="modGlobalSearchCount"></span>
      </div>
      <div class="mod-hint" id="modGlobalLivingNote" hidden style="padding:8px 10px;border-radius:10px;background:rgba(255,159,10,.1);border:1px solid rgba(255,159,10,.3);color:#ffd27a"></div>
      <div class="mod-hlist" id="modGlobalSearchList"></div>
    </div>
    <div class="mod-foot">
      <button type="button" class="mod-btn" id="modSearchDone">关闭</button>
    </div>
  </div>
</div>

<div class="mod-modal" id="modRankModal" hidden role="dialog" aria-modal="true" aria-labelledby="modRankTitle">
  <div class="mod-dialog wide">
    <div class="mod-head">
      <h3 id="modRankTitle">🏆 全能力排行榜</h3>
      <button type="button" class="mod-close" id="modRankClose" aria-label="关闭">×</button>
    </div>
    <div class="mod-body">
      <div class="mod-filter-bar">
        <div class="mod-scope-tabs" id="modRankScopeRow">
          <button type="button" class="mod-chip active" data-rscope="mine">我的图鉴榜</button>
          <button type="button" class="mod-chip" data-rscope="hist">全库历史名人榜</button>
        </div>
        <span class="mod-hint" id="modRankStatus"></span>
      </div>
      <div class="mod-sec" style="gap:8px">
        <div class="mod-sec-title"><span>基础维度</span></div>
        <div class="mod-presets" id="modRankCoreRow">
          <button type="button" class="mod-chip active" data-rmetric="core:score">综合评分</button>
          <button type="button" class="mod-chip" data-rmetric="core:attr0">体质</button>
          <button type="button" class="mod-chip" data-rmetric="core:attr1">智力</button>
          <button type="button" class="mod-chip" data-rmetric="core:attr2">幸福</button>
          <button type="button" class="mod-chip" data-rmetric="core:attr3">名气</button>
          <button type="button" class="mod-chip" data-rmetric="core:attr4">相貌</button>
          <button type="button" class="mod-chip" data-rmetric="core:attr5">运气</button>
          <button type="button" class="mod-chip" data-rmetric="core:life">一生寿命</button>
        </div>
        <div class="mod-sec-title" style="margin-top:4px"><span>全部专项天赋 / 技能排行（按人类史排名越小越强）</span></div>
        <div class="mod-presets" id="modRankQuickTalents"></div>
        <div class="mod-row-inline">
          <input type="search" id="modRankAbilitySearch" class="mod-search-input" placeholder="筛选专项能力（如：篮球、数学、歌唱、谋略、编程、物理...）" autocomplete="off">
          <select class="mod-select" id="modRankAbilitySelect" aria-label="选择专项能力排行榜"></select>
        </div>
      </div>
      <div class="mod-hlist" id="modRankList"></div>
    </div>
    <div class="mod-foot">
      <button type="button" class="mod-btn" id="modRankDone">关闭</button>
    </div>
  </div>
</div>

<div class="mod-modal" id="modProgressModal" hidden role="dialog" aria-modal="true" aria-labelledby="modProgTitle">
  <div class="mod-dialog" style="width:min(440px,100%)">
    <div class="mod-head">
      <h3 id="modProgTitle">⚡ 正在批量抽卡</h3>
    </div>
    <div class="mod-body">
      <p id="modProgStatus" style="margin:0;font-size:14px;font-weight:700;color:#f6e6bd">准备中...</p>
      <div class="mod-progress-track"><div class="mod-progress-fill" id="modProgFill"></div></div>
      <p class="mod-hint" id="modProgCounts">UR 0 · SSR 0 · SR 0</p>
    </div>
    <div class="mod-foot">
      <button type="button" class="mod-btn gold" id="modProgStop">提前停止并结算</button>
    </div>
  </div>
</div>

<div class="mod-modal" id="multiPullModal" hidden role="dialog" aria-modal="true" aria-labelledby="multiPullTitle">
  <div class="mod-dialog wide">
    <div class="mod-head">
      <h3 id="multiPullTitle">连抽结算</h3>
      <button type="button" class="mod-close" id="multiPullClose" aria-label="关闭">×</button>
    </div>
    <div class="mod-body">
      <div class="mod-summary-bar" id="multiSummaryBar"></div>
      <div class="mod-filter-bar">
        <div class="mod-presets" id="multiFilterRow">
          <button type="button" class="mod-chip active" data-mfilter="ALL">全部</button>
          <button type="button" class="mod-chip" data-mfilter="NEW">仅 NEW</button>
          <button type="button" class="mod-chip" data-mfilter="4">UR</button>
          <button type="button" class="mod-chip" data-mfilter="3">SSR</button>
          <button type="button" class="mod-chip" data-mfilter="2">SR</button>
          <button type="button" class="mod-chip" data-mfilter="1">R</button>
          <button type="button" class="mod-chip" data-mfilter="0">N</button>
        </div>
        <button type="button" class="mod-chip" id="multiSortToggle">排序：按稀有度</button>
      </div>
      <div class="mod-result-grid" id="multiResultGrid"></div>
    </div>
    <div class="mod-foot">
      <button type="button" class="mod-btn gold" id="multiPullAgain">再来百连</button>
      <button type="button" class="mod-btn" id="multiPullDone">关闭</button>
    </div>
  </div>
</div>

<div id="modToast" role="status" aria-live="polite"></div>
"""

MOD_JS_CORE = r"""
/* ===== 100bcards 百连魔改逻辑 ===== */
const modToastEl=byId('modToast');
let modToastTimer=0;
function modToast(msg){
  if(!modToastEl)return;
  modToastEl.textContent=msg;
  modToastEl.classList.add('show');
  clearTimeout(modToastTimer);
  modToastTimer=setTimeout(()=>modToastEl.classList.remove('show'),2400);
}
function resetPendingForMod(){
  pending=null;save.pending=null;
  if(save.parked)save.parked={};
  storeSave();
}
function refreshModCountViews(){
  renderTray();renderPile();updateMarketDot();
  if(screen==='market')renderMarket();
}
function refreshMarketInstant(){
  restock(marketState());
  storeSave();
  if(screen==='market')renderMarket();
  else updateMarketDot();
  modToast('已刷新市场货架');
}
function claimAllPackKinds(){
  let added=0;
  for(const [k,kind] of Object.entries(PACK_KINDS)){
    if(k==='past'||k==='namesake')continue;
    const cards=k==='mega'?10:(kind.famous||k==='gold'||k==='base'?1:3);
    const key=`${k}:${cards}`;
    if(!validPackKey(key))continue;
    save.packs[key]=Math.max(save.packs[key]??0,10);
    added++;
  }
  storeSave();syncCurrentPack();renderTray();updateMarketDot();
  modToast(`已发放全部 ${added} 种卡包（每种至少 10 包）`);
}

let returnModalId=null;
let multiPullCancel=false;
let lastMultiState={packKey:'base:1',packCount:100,cards:[],lvBefore:1,lvAfter:1,newCount:0,filter:'ALL',sortByTier:true,shown:120};
const MULTI_PAGE_SIZE=120;

document.body.classList.toggle('mod-low-power',modCfg.lowPower);

function binderSearchText(key){
  let txt=binderSearchMemo.get(key);
  if(txt!==undefined)return txt;
  try{
    const p=loadCollectedPerson(key);
    const en=p.historical?(historicalById.get(p.id)?.[16]||''):'';
    txt=`${nameOf(p)} ${p.name||''} ${en} ${p.role||''} ${p.place||''} ${p.birthplace||''} ${p.country||''} ${p.era||''}`.toLowerCase();
  }catch{txt='';}
  binderSearchMemo.set(key,txt);
  return txt;
}

function cachePersonSearchAndStats(who,k){
  if(!binderStats.has(k)){
    try{binderStats.set(k,{tier:who.tier,score:who.score,values:[...who.attributes.map(stat=>stat.score),who.life??-1],tags:who.tags.map(t=>[t.i,t.rank,t.tier])});}catch{}
  }
  if(!binderSearchMemo.has(k)){
    try{
      const en=who.historical?(historicalById.get(who.id)?.[16]||''):'';
      binderSearchMemo.set(k,`${nameOf(who)} ${who.name||''} ${en} ${who.role||''} ${who.place||''} ${who.birthplace||''} ${who.country||''} ${who.era||''}`.toLowerCase());
    }catch{}
  }
}

function updateSaveStatsUI(){
  const el=byId('modSaveStats');if(!el)return;
  let bytes=0;
  try{bytes=(localStorage.getItem(STORE)||'').length;}catch{}
  const kb=(bytes/1024).toFixed(1);
  el.textContent=`本地存档占用：${kb} KB（已收录 ${save.keys.length} 张）`;
}

function slimArchiveSave(){
  const fav=new Set(save.favorites);
  const kept=[];
  let removed=0;
  for(const k of save.keys){
    if(fav.has(k)||keyTier(k)>=2){kept.push(k);}
    else{
      removed++;
      delete save.cardWishes[k];
      if(save.pastLives)delete save.pastLives[k];
      if(save.nameOverrides)delete save.nameOverrides[k];
    }
  }
  save.keys=kept;
  ownedKeySet=null;ownedKeyRef=null;ownedKeyLen=-1;
  storeSave();
  counters();
  if(screen==='binder'){binderPage=0;renderBinder();}
  updateSaveStatsUI();
  modToast(removed?`已清理 ${removed} 张未收藏 N/R 卡，保留 ${kept.length} 张`:'没有可清理的未收藏 N/R 卡');
}

function closeOverlayModal(id){
  const el=byId(id);if(el)el.hidden=true;
  if(screen==='result')prepareNext();
  else if(screen==='home')wakePack();
}

function closeMultiModal(){
  closeOverlayModal('multiPullModal');
}

function renderMultiResults(){
  const bar=byId('multiSummaryBar'),grid=byId('multiResultGrid'),sortBtn=byId('multiSortToggle');
  const st=lastMultiState;
  const counts=[0,0,0,0,0];
  for(const item of st.cards)counts[item.tier]++;
  const lvTxt=st.lvAfter>st.lvBefore?`Lv.${st.lvBefore} → Lv.${st.lvAfter}`:`Lv.${st.lvAfter}`;
  bar.innerHTML=`<div class="mod-stat-pills">
    <span class="mod-pill">共 ${st.cards.length} 张</span>
    <span class="mod-pill" style="color:#4ade80">NEW ${st.newCount}</span>
    <span class="mod-pill">${lvTxt}</span>
  </div>
  <div class="mod-stat-pills">
    <span class="mod-pill mod-tier-UR">UR ${counts[4]}</span>
    <span class="mod-pill mod-tier-SSR">SSR ${counts[3]}</span>
    <span class="mod-pill mod-tier-SR">SR ${counts[2]}</span>
    <span class="mod-pill mod-tier-R">R ${counts[1]}</span>
    <span class="mod-pill mod-tier-N">N ${counts[0]}</span>
  </div>`;
  sortBtn.textContent='排序：'+(st.sortByTier?'按稀有度':'按抽卡顺序');
  let list=st.cards.map((item,idx)=>({item,idx}));
  if(st.filter==='NEW')list=list.filter(x=>x.item.isNew);
  else if(st.filter!=='ALL'){const t=Number(st.filter);list=list.filter(x=>x.item.tier===t);}
  if(st.sortByTier)list.sort((a,b)=>(b.item.tier-a.item.tier)||(b.item.score-a.item.score)||(a.idx-b.idx));
  const shownCountLimit=Math.min(list.length,st.shown||MULTI_PAGE_SIZE);
  const visible=list.slice(0,shownCountLimit);
  let htmlStr=visible.length?visible.map(({item,idx})=>{
    const grade=RARITIES[item.tier].key,birth=item.birth||'未知';
    const sub=`${calendar(item.year)} · ${birth}${item.historical?' ★':''}`;
    return `<button type="button" class="mod-card-item t-${grade}" data-midx="${idx}">
      <div class="mod-card-top">
        <span class="mod-tier-tag mod-tier-${grade}">${grade} · ${item.score}</span>
        ${item.isNew?'<span class="mod-new-badge">NEW</span>':''}
      </div>
      <div class="mod-card-name">${safe(item.name)}</div>
      <div class="mod-card-meta">${safe(sub)}</div>
    </button>`;
  }).join(''):'<p class="mod-hint" style="grid-column:1/-1;text-align:center;padding:24px 0">当前筛选下没有卡片</p>';
  if(list.length>shownCountLimit){
    htmlStr+=`<div class="mod-load-more-wrap"><button type="button" class="mod-btn" id="multiLoadMore">加载更多（已显示 ${shownCountLimit} / ${list.length} 张）</button></div>`;
  }
  grid.innerHTML=htmlStr;
}

function runInstantMultiPull(requestCount){
  if(multiPullRunning||opening||batchOpening||chestBusy)return;
  if(namePackKind()){modToast('前世/同名包需输入姓名，请先切换到其他卡包再连抽');return;}
  const packKey=save.currentPack;
  if(!modCfg.infinitePacks&&!(save.packs[packKey]>0)){modToast('当前卡包数量不足');return;}
  if(modCfg.infinitePacks&&!(save.packs[packKey]>0)){save.packs[packKey]=99;renderPile();}
  const count=modCfg.infinitePacks?Math.max(1,Math.min(10000,Math.floor(requestCount||100))):Math.min(Math.max(1,Math.floor(requestCount||100)),save.packs[packKey]);
  multiPullRunning=true;
  multiPullCancel=false;
  const pull100Btn=byId('modPull100'),pull10Btn=byId('modPull10'),pull10000Btn=byId('modPull10000'),againBtn=byId('multiPullAgain');
  const orig100=pull100Btn.textContent,orig10000=pull10000Btn.textContent;
  pull100Btn.disabled=true;pull10Btn.disabled=true;pull10000Btn.disabled=true;againBtn.disabled=true;
  byId('modPanelModal').hidden=true;
  byId('multiPullModal').hidden=true;
  const showProg=count>=200;
  const progModal=byId('modProgressModal'),progFill=byId('modProgFill'),progStatus=byId('modProgStatus'),progCounts=byId('modProgCounts');
  if(showProg){
    progFill.style.width='0%';
    progStatus.textContent=`准备抽取 0 / ${count} 包...`;
    progCounts.textContent='UR 0 · SSR 0 · SR 0';
    progModal.hidden=false;
  }
  const ownedSet=getOwnedSet();
  modRecentNames=new Set(save.keys.slice(-99).map(item=>identityOf(Number(item.split(':')[0])).name));
  const lvBefore=save.level.lv;
  const results=[];
  const tierSeen=[0,0,0,0,0];
  let done=0,newTotal=0;
  const budgetMs=modCfg.lowPower?10:18,pauseMs=modCfg.lowPower?12:0;
  const step=()=>{
    try{
      const t0=performance.now();
      const totalCardsPerPack=packCards(packKey);
      let slicePacks=0;
      while(done<count&&!multiPullCancel){
        const progress=packPityProgress();
        const first=drawFromPack(packKey,save.drama,progress.lv);
        const packPeople=[];
        const collectOne=(who,queue)=>{
          const k=personKey(who);
          const isNew=!ownedSet.has(k);
          if(isNew)newTotal++;
          collectCard(who,queue);
          advancePackPity(progress,who.tier);
          packPeople.push(who);
          tierSeen[who.tier]++;
          if(modRecentNames){
            if(modRecentNames.size>=99){const oldest=modRecentNames.values().next().value;modRecentNames.delete(oldest);}
            modRecentNames.add(who.name);
          }
          if(!trophyMemo.has(k)){
            try{
              trophyMemo.set(k,{tier:who.tier,place:who.place,birth:who.birth,era:TROPHY_ERAS.filter(y=>who.birth>=y).length,life:who.life,age:who.age,role:who.role,hist:!!who.historical,attr:who.attributes.map(a=>a.tier),low:Math.min(...who.attributes.map(a=>a.score)),tags:who.tags.map(t=>[t.i,t.tier])});
            }catch{}
          }
          cachePersonSearchAndStats(who,k);
          results.push({key:k,tier:who.tier,score:who.score,name:nameOf(who),year:who.year,birth:who.birthplace||who.country||'未知',historical:!!who.historical,isNew});
        };
        save.draws++;trophyDay();
        collectOne(first.person,first.queue);
        for(let n=1;n<totalCardsPerPack;n++){
          const next=drawFromPack(packKey,save.drama,progress.lv);
          const who=availableWish(next.person,new Set(save.wishHistory));
          collectOne(who,next.queue);
        }
        trophyOnPack(packKey,packPeople);
        pityAfterPack(packPeople);
        for(const who of packPeople)gainExp(who.tier);
        if(!modCfg.infinitePacks&&save.packs[packKey]){
          save.packs[packKey]--;
          if(!save.packs[packKey])delete save.packs[packKey];
        }
        done++;slicePacks++;
        if(slicePacks>=80||(slicePacks%8===0&&(performance.now()-t0)>=budgetMs))break;
      }
      const pct=Math.min(100,Math.round(100*done/count));
      if(showProg){
        progFill.style.width=pct+'%';
        progStatus.textContent=`已抽取 ${done} / ${count} 包（${pct}%）`;
        progCounts.textContent=`UR ${tierSeen[4]} · SSR ${tierSeen[3]} · SR ${tierSeen[2]} · NEW ${newTotal}`;
      }else{
        pull100Btn.textContent=`抽取中 ${done}/${count}...`;
      }
      if(done<count&&!multiPullCancel){setTimeout(step,pauseMs);return;}
      if(!modCfg.infinitePacks&&!save.packs[save.currentPack])save.currentPack=ownedPacks()[0]??'base:1';
      save.pending=null;pending=null;
      modRecentNames=null;
      multiPullRunning=false;
      if(showProg)progModal.hidden=true;
      storeSave();
      shownFromSave();renderLevel();renderChest();counters();syncCurrentPack();checkTrophies(done>=500);updateMarketDot();
      const bestTier=tierSeen[4]?4:tierSeen[3]?3:tierSeen[2]?2:tierSeen[1]?1:0;
      try{sfx('reveal',bestTier);}catch{}
      lastMultiState={
        packKey,packCount:done,cards:results,lvBefore,lvAfter:save.level.lv,
        newCount:newTotal,filter:'ALL',sortByTier:true,shown:MULTI_PAGE_SIZE
      };
      byId('multiPullTitle').textContent=`${packKind(packKey).name} · ${done} 连抽结算`+(multiPullCancel?'（已提前停止）':'');
      byId('multiPullAgain').textContent=`再来 ${count} 连`;
      byId('multiFilterRow').querySelectorAll('[data-mfilter]').forEach(b=>b.classList.toggle('active',b.dataset.mfilter==='ALL'));
      renderMultiResults();
      byId('multiPullModal').hidden=false;
      pull100Btn.disabled=false;pull10Btn.disabled=false;pull10000Btn.disabled=false;againBtn.disabled=false;
      pull100Btn.textContent=orig100;pull10000Btn.textContent=orig10000;
      if(storageIssue)modToast('警告：浏览器本地存储已满，建议打开魔改面板瘦身存档');
    }catch(err){
      console.error('Multi pull error',err);
      modRecentNames=null;
      multiPullRunning=false;
      if(showProg)progModal.hidden=true;
      pull100Btn.disabled=false;pull10Btn.disabled=false;pull10000Btn.disabled=false;againBtn.disabled=false;
      pull100Btn.textContent=orig100;pull10000Btn.textContent=orig10000;
      modToast('连抽异常：'+err.message);
    }
  };
  setTimeout(step,0);
}

/* 魔改面板初始化与事件绑定 */
(function initModUI(){
  const TIER_NAMES=['N','R','SR','SSR','UR'];
  const PRESETS={
    vanilla100:[62.1,31.0,6.2,0.62,0.06],
    lucky:[20,30,25,18,7],
    gold:[0,0,20,50,30],
    allur:[0,0,0,0,100]
  };
  const oddsList=byId('modOddsList');
  oddsList.innerHTML=TIER_NAMES.map((name,i)=>`<div class="mod-odds-row">
    <span class="mod-tier-tag mod-tier-${name}">${name}</span>
    <input type="range" min="0" max="100" step="0.1" data-tier-range="${i}" aria-label="${name} 权重滑块">
    <input type="number" class="mod-num" min="0" max="100000" step="0.1" data-tier-num="${i}" aria-label="${name} 权重数值">
    <span class="mod-pct" data-tier-pct="${i}">0%</span>
  </div>`).join('');

  const packSel=byId('modPackSelect');
  packSel.innerHTML=Object.entries(PACK_KINDS).map(([k,kind])=>{
    const cards=k==='mega'?10:(kind.famous||k==='gold'||k==='base'?1:3);
    return `<option value="${k}:${cards}">${safe(kind.name)} (${k}:${cards})</option>`;
  }).join('');

  function syncModPanelUI(){
    byId('modCustomOddsChk').checked=modCfg.customOdds;
    byId('modOverrideAllChk').checked=modCfg.overrideAllPacks;
    byId('modInfiniteChk').checked=modCfg.infinitePacks;
    byId('modLowPowerChk').checked=modCfg.lowPower;
    byId('modCustomCount').value=modCfg.batchCount;
    const sum=modCfg.weights.reduce((a,b)=>a+Math.max(0,Number(b)||0),0);
    for(let i=0;i<5;i++){
      const v=Math.max(0,Number(modCfg.weights[i])||0);
      oddsList.querySelector(`[data-tier-range="${i}"]`).value=Math.min(100,v);
      oddsList.querySelector(`[data-tier-num="${i}"]`).value=Number(v.toFixed(2));
      const pct=sum>0?(100*v/sum):0;
      oddsList.querySelector(`[data-tier-pct="${i}"]`).textContent=pct.toFixed(2)+'%';
    }
    if([...packSel.options].some(o=>o.value===save.currentPack))packSel.value=save.currentPack;
    updateSaveStatsUI();
  }

  function applyModOddsChange(){
    applyLevel();
    saveModCfg();
    resetPendingForMod();
    syncModPanelUI();
  }

  function openModPanel(){
    syncModPanelUI();
    byId('modPanelModal').hidden=false;
  }
  function closeModPanel(){
    byId('modPanelModal').hidden=true;
    if(screen==='home')wakePack();
  }

  byId('modFab').addEventListener('click',openModPanel);
  byId('modOpenBtn').addEventListener('click',openModPanel);
  byId('modPanelClose').addEventListener('click',closeModPanel);
  byId('modPanelDone').addEventListener('click',closeModPanel);
  byId('modPanelModal').addEventListener('click',e=>{if(e.target===byId('modPanelModal'))closeModPanel();});

  byId('modCustomOddsChk').addEventListener('change',e=>{
    modCfg.customOdds=e.target.checked;
    applyModOddsChange();
    modToast(modCfg.customOdds?'已启用自定义概率':'已恢复原版等级概率');
  });
  byId('modOverrideAllChk').addEventListener('change',e=>{
    modCfg.overrideAllPacks=e.target.checked;
    applyModOddsChange();
  });
  byId('modInfiniteChk').addEventListener('change',e=>{
    modCfg.infinitePacks=e.target.checked;
    if(modCfg.infinitePacks&&!(save.packs[BASIC_PACK]>0))save.packs[BASIC_PACK]=99;
    saveModCfg();storeSave();refreshModCountViews();updateBaseBatchButton();
    modToast(modCfg.infinitePacks?'已开启无限卡包 & 市场免冷却':'已关闭无限卡包');
  });
  byId('modLowPowerChk').addEventListener('change',e=>{
    modCfg.lowPower=e.target.checked;
    document.body.classList.toggle('mod-low-power',modCfg.lowPower);
    saveModCfg();
    if(screen==='home')wakePack();
    modToast(modCfg.lowPower?'已开启低耗省电模式':'已关闭低耗省电模式');
  });
  byId('modSlimSaveBtn').addEventListener('click',slimArchiveSave);

  oddsList.addEventListener('input',e=>{
    const rIdx=e.target.dataset.tierRange,nIdx=e.target.dataset.tierNum;
    const idx=rIdx!==undefined?Number(rIdx):nIdx!==undefined?Number(nIdx):-1;
    if(idx<0)return;
    modCfg.weights[idx]=Math.max(0,Number(e.target.value)||0);
    if(!modCfg.weights.some(w=>w>0))modCfg.weights[0]=1;
    modCfg.customOdds=true;
    applyModOddsChange();
  });

  byId('modPresetRow').addEventListener('click',e=>{
    const btn=e.target.closest('[data-preset]');if(!btn)return;
    const preset=PRESETS[btn.dataset.preset];if(!preset)return;
    modCfg.weights=preset.slice();
    modCfg.customOdds=true;
    applyModOddsChange();
    modToast('已应用预设：'+btn.textContent);
  });

  byId('modNormBtn').addEventListener('click',()=>{
    const sum=modCfg.weights.reduce((a,b)=>a+Math.max(0,Number(b)||0),0);
    modCfg.weights=sum>0?modCfg.weights.map(w=>Number((100*Math.max(0,w)/sum).toFixed(2))):[100,0,0,0,0];
    applyModOddsChange();
    modToast('已归一化到 100%');
  });

  byId('modEquipPackBtn').addEventListener('click',()=>{
    const key=packSel.value;if(!key)return;
    save.packs[key]=Math.max(save.packs[key]??0,10);
    save.currentPack=key;
    resetPendingForMod();
    syncCurrentPack();renderPile();
    modToast('已切换并装备：'+packKind(key).name);
  });

  byId('modRefreshShelf').addEventListener('click',refreshMarketInstant);
  byId('modPanelRefreshMarket').addEventListener('click',refreshMarketInstant);
  byId('modClaimAllPacks').addEventListener('click',claimAllPackKinds);
  byId('modPanelClaimAll').addEventListener('click',claimAllPackKinds);

  byId('modPull10').addEventListener('click',()=>runInstantMultiPull(10));
  byId('modPull100').addEventListener('click',()=>runInstantMultiPull(100));
  byId('modPull10000').addEventListener('click',()=>runInstantMultiPull(10000));
  byId('modPanelPull10').addEventListener('click',()=>runInstantMultiPull(10));
  byId('modPanelPull100').addEventListener('click',()=>runInstantMultiPull(100));
  byId('modPanelPull1000').addEventListener('click',()=>runInstantMultiPull(1000));
  byId('modPanelPull10000').addEventListener('click',()=>runInstantMultiPull(10000));
  byId('modPanelPullN').addEventListener('click',()=>{
    const n=Math.max(1,Math.min(10000,Math.floor(Number(byId('modCustomCount').value)||100)));
    modCfg.batchCount=n;saveModCfg();
    runInstantMultiPull(n);
  });
  byId('modProgStop').addEventListener('click',()=>{
    multiPullCancel=true;
    byId('modProgStatus').textContent='正在停止并结算已抽卡片...';
  });

  byId('multiPullClose').addEventListener('click',closeMultiModal);
  byId('multiPullDone').addEventListener('click',closeMultiModal);
  byId('multiPullModal').addEventListener('click',e=>{if(e.target===byId('multiPullModal'))closeMultiModal();});
  byId('multiPullAgain').addEventListener('click',()=>runInstantMultiPull(lastMultiState.packCount||100));

  byId('multiFilterRow').addEventListener('click',e=>{
    const btn=e.target.closest('[data-mfilter]');if(!btn)return;
    lastMultiState.filter=btn.dataset.mfilter;
    lastMultiState.shown=MULTI_PAGE_SIZE;
    byId('multiFilterRow').querySelectorAll('[data-mfilter]').forEach(b=>b.classList.toggle('active',b===btn));
    renderMultiResults();
  });
  byId('multiSortToggle').addEventListener('click',()=>{
    lastMultiState.sortByTier=!lastMultiState.sortByTier;
    lastMultiState.shown=MULTI_PAGE_SIZE;
    renderMultiResults();
  });
  byId('multiResultGrid').addEventListener('click',e=>{
    if(e.target.closest('#multiLoadMore')){
      lastMultiState.shown=(lastMultiState.shown||MULTI_PAGE_SIZE)+MULTI_PAGE_SIZE;
      renderMultiResults();
      return;
    }
    const cardBtn=e.target.closest('[data-midx]');if(!cardBtn)return;
    const item=lastMultiState.cards[Number(cardBtn.dataset.midx)];if(!item)return;
    const person=loadCollectedPerson(item.key);
    returnModalId='multiPullModal';
    byId('multiPullModal').hidden=true;
    renderPerson(person,'binder',false);
  });
  for(const navId of ['homeButton','binderButton','trophyButton','marketButton']){
    byId(navId).addEventListener('click',()=>{returnModalId=null;},true);
  }

  /* ===== 图鉴搜索 ===== */
  const bInput=byId('binderSearchInput'),bClear=byId('binderSearchClear');
  let bTimer=0;
  function applyBinderQuery(){
    binderQuery=(bInput.value||'').trim().toLowerCase();
    bClear.hidden=!binderQuery;
    binderPage=0;
    renderBinder();
  }
  bInput.addEventListener('input',()=>{clearTimeout(bTimer);bTimer=setTimeout(applyBinderQuery,180);});
  bClear.addEventListener('click',()=>{bInput.value='';applyBinderQuery();bInput.focus();});

  /* ===== 全库历史人物搜索 ===== */
  let histSearchIndex=null,histPeakMap=null,histLivingIndex=null;
  function getHistIndex(){
    if(histSearchIndex)return histSearchIndex;
    histPeakMap=new Map();
    for(let t=RARITIES.length-1;t>=0;t--){
      for(const [,{identity,start,score}] of HISTORICAL_TIERS[t]){
        const prev=histPeakMap.get(identity.id);
        if(!prev||t>prev.tier||(t===prev.tier&&score>prev.score))histPeakMap.set(identity.id,{tier:t,start,score});
      }
    }
    histSearchIndex=HISTORICAL_ROWS.filter(r=>!retiredHistoricalIds.has(r[0])).map(r=>{
      const pk=histPeakMap.get(r[0])||{tier:0,start:0,score:0};
      const en=r[16]||'';
      return {
        id:r[0],name:r[1],role:r[3]||'',country:r[9]||'',region:r[10]||'',en,
        tier:pk.tier,start:pk.start,score:pk.score,
        hay:`${r[1]} ${en} ${r[3]||''} ${r[9]||''} ${r[10]||''} ${r[0]}`.toLowerCase()
      };
    }).sort((a,b)=>(b.tier-a.tier)||(b.score-a.score));
    histLivingIndex=(typeof HISTORICAL_ROWS_ALL!=='undefined'?HISTORICAL_ROWS_ALL:[]).filter(r=>r[7]===null).map(r=>{
      const en=r[16]||'';
      return {id:r[0],name:r[1],role:r[3]||'',country:r[9]||'',en,hay:`${r[1]} ${en} ${r[3]||''} ${r[9]||''}`.toLowerCase()};
    });
    return histSearchIndex;
  }
  function getPeakHistoricalCard(id){
    getHistIndex();
    const pk=histPeakMap.get(id),identity=identityOf(id);
    return snapshot(identity,pk?pk.start:Math.floor(identity.maxAge*0.6));
  }
  function ownedIdSet(){
    return new Set(save.keys.map(k=>Number(k.split(':')[0])));
  }
  function collectHistoricalById(id){
    const p=getPeakHistoricalCard(id),k=personKey(p);
    collectCard(p,save.drama.queue);
    cachePersonSearchAndStats(p,k);
    storeSave();counters();
    if(screen==='binder')renderBinder();
    modToast(`已将「${nameOf(p)}」收入图鉴`);
  }

  let searchFilter='ALL',searchShown=60;
  function renderGlobalSearch(){
    const idx=getHistIndex(),ownedIds=ownedIdSet();
    const q=(byId('modGlobalSearchInput').value||'').trim().toLowerCase();
    let list=idx;
    if(q)list=list.filter(x=>x.hay.includes(q));
    if(searchFilter==='OWNED')list=list.filter(x=>ownedIds.has(x.id));
    else if(searchFilter==='UNOWNED')list=list.filter(x=>!ownedIds.has(x.id));
    const livingNote=byId('modGlobalLivingNote');
    if(q){
      const livingMatches=histLivingIndex.filter(x=>x.hay.includes(q)).slice(0,5);
      if(livingMatches.length){
        livingNote.hidden=false;
        livingNote.textContent='注：以下人物在原始数据中为在世状态（游戏规则默认未纳入可抽卡池）：'+livingMatches.map(x=>`${x.name}${x.en?' ('+x.en+')':''}·${x.role}`).join('；');
      }else livingNote.hidden=true;
    }else livingNote.hidden=true;

    byId('modGlobalSearchCount').textContent=`匹配 ${list.length} 位可抽历史人物`;
    const vis=list.slice(0,searchShown);
    const el=byId('modGlobalSearchList');
    let out=vis.length?vis.map(item=>{
      const grade=RARITIES[item.tier].key,owned=ownedIds.has(item.id);
      const sub=[item.en,item.role,item.country].filter(Boolean).join(' · ');
      return `<div class="mod-hrow">
        <div class="mod-hrow-main">
          <span class="mod-tier-tag mod-tier-${grade}">${grade} · ${item.score}</span>
          <div class="mod-hrow-info">
            <div class="mod-hrow-title"><span>${safe(item.name)}</span>${owned?'<span class="mod-owned-tag">已收录</span>':''}</div>
            <div class="mod-hrow-sub">${safe(sub)}</div>
          </div>
        </div>
        <div class="mod-hrow-actions">
          <button type="button" class="mod-chip" data-spreview="${item.id}">预览</button>
          <button type="button" class="mod-chip active" data-scollect="${item.id}">${owned?'再收一次':'收入图鉴'}</button>
        </div>
      </div>`;
    }).join(''):'<p class="mod-hint" style="text-align:center;padding:24px 0">没有找到匹配的可抽历史人物</p>';
    if(list.length>searchShown){
      out+=`<div class="mod-load-more-wrap"><button type="button" class="mod-btn" id="modSearchMore">加载更多（已显示 ${vis.length} / ${list.length}）</button></div>`;
    }
    el.innerHTML=out;
  }
  function openSearchModal(){
    byId('modPanelModal').hidden=true;
    searchShown=60;
    renderGlobalSearch();
    byId('modSearchModal').hidden=false;
    setTimeout(()=>byId('modGlobalSearchInput').focus(),30);
  }

  let sTimer=0;
  byId('modGlobalSearchInput').addEventListener('input',()=>{clearTimeout(sTimer);sTimer=setTimeout(()=>{searchShown=60;renderGlobalSearch();},150);});
  byId('modSearchFilterRow').addEventListener('click',e=>{
    const btn=e.target.closest('[data-sfilter]');if(!btn)return;
    searchFilter=btn.dataset.sfilter;searchShown=60;
    byId('modSearchFilterRow').querySelectorAll('[data-sfilter]').forEach(b=>b.classList.toggle('active',b===btn));
    renderGlobalSearch();
  });
  byId('modGlobalSearchList').addEventListener('click',e=>{
    if(e.target.closest('#modSearchMore')){searchShown+=60;renderGlobalSearch();return;}
    const pv=e.target.closest('[data-spreview]');
    if(pv){
      const p=getPeakHistoricalCard(Number(pv.dataset.spreview));
      returnModalId='modSearchModal';
      byId('modSearchModal').hidden=true;
      renderPerson(p,'binder',false);
      return;
    }
    const cl=e.target.closest('[data-scollect]');
    if(cl){
      collectHistoricalById(Number(cl.dataset.scollect));
      renderGlobalSearch();
    }
  });
  byId('modQuickSearch').addEventListener('click',openSearchModal);
  byId('binderOpenGlobalSearch').addEventListener('click',openSearchModal);
  byId('modPanelOpenSearch').addEventListener('click',openSearchModal);
  byId('modSearchClose').addEventListener('click',()=>closeOverlayModal('modSearchModal'));
  byId('modSearchDone').addEventListener('click',()=>closeOverlayModal('modSearchModal'));
  byId('modSearchModal').addEventListener('click',e=>{if(e.target===byId('modSearchModal'))closeOverlayModal('modSearchModal');});

  /* ===== 全能力排行榜 ===== */
  let rankScope='mine',rankMetric='core:score',rankShown=60;
  let histFullRankCache=null,histFullRankBuilding=false;
  const quickTalentNames=['篮球','数学','算术','物理','逻辑推理','绘画','歌唱','谋略','口才','爆发力','编程'];
  byId('modRankQuickTalents').innerHTML=quickTalentNames.map(n=>{
    const idx=ABILITY_INDEX_BY_NAME.get(n);
    return idx!==undefined?`<button type="button" class="mod-chip" data-rmetric="ab:${idx}">${safe(n)}</button>`:'';
  }).join('');

  function ensureHistRankCache(cb){
    if(histFullRankCache){cb();return;}
    if(histFullRankBuilding)return;
    histFullRankBuilding=true;
    const idxList=getHistIndex();
    const out=[];
    let pos=0;
    byId('modRankStatus').textContent='正在构建全库名人能力索引 0%...';
    byId('modRankList').innerHTML='<p class="mod-hint" style="text-align:center;padding:24px 0">正在索引全部历史人物六维属性与专项能力...</p>';
    const chunk=()=>{
      const end=Math.min(idxList.length,pos+250);
      while(pos<end){
        const item=idxList[pos++];
        const p=getPeakHistoricalCard(item.id);
        out.push({
          id:item.id,key:personKey(p),name:nameOf(p),role:p.role||item.role,country:item.country,
          tier:p.tier,score:p.score,values:[...p.attributes.map(a=>a.score),p.life??-1],
          tags:p.tags.map(t=>[t.i,t.rank,t.tier]),life:p.life
        });
      }
      if(pos<idxList.length){
        byId('modRankStatus').textContent=`正在构建全库名人能力索引 ${Math.round(100*pos/idxList.length)}%...`;
        setTimeout(chunk,0);
        return;
      }
      histFullRankCache=out;
      histFullRankBuilding=false;
      cb();
    };
    setTimeout(chunk,0);
  }

  function renderRankAbilitySelect(){
    const q=(byId('modRankAbilitySearch').value||'').trim().toLowerCase();
    const counts=new Int32Array(ABILITIES.length);
    if(rankScope==='mine'){
      for(const k of save.keys){
        const st=collectionStats(k);
        if(st.tags)for(const [ti] of st.tags)counts[ti]++;
      }
    }else if(histFullRankCache){
      for(const row of histFullRankCache)for(const [ti] of row.tags)counts[ti]++;
    }
    const items=[];
    for(let i=0;i<ABILITIES.length;i++){
      const ab=ABILITIES[i];
      if(q&&!`${ab.name} ${ab.description} ${ab.examples||''}`.toLowerCase().includes(q))continue;
      items.push({i,name:ab.name,cnt:counts[i]});
    }
    items.sort((a,b)=>(b.cnt>0)-(a.cnt>0)||(b.cnt-a.cnt)||(a.i-b.i));
    const sel=byId('modRankAbilitySelect');
    const unit=rankScope==='mine'?'张':'人';
    sel.innerHTML=`<option value="">-- 从全部 ${ABILITIES.length} 项专项能力中选择 (${items.length} 项) --</option>`+
      items.map(it=>`<option value="ab:${it.i}">${safe(it.name)}（${it.cnt}${unit}）</option>`).join('');
    if(rankMetric.startsWith('ab:')&&[...sel.options].some(o=>o.value===rankMetric))sel.value=rankMetric;
  }

  function metricLabel(){
    if(rankMetric==='core:score')return '综合评分';
    if(rankMetric==='core:life')return '一生寿命';
    if(rankMetric.startsWith('core:attr'))return ATTRIBUTES[Number(rankMetric.slice(9))].name;
    if(rankMetric.startsWith('ab:'))return ABILITIES[Number(rankMetric.slice(3))].name;
    return '排行';
  }

  function syncRankMetricChips(){
    document.querySelectorAll('#modRankCoreRow [data-rmetric],#modRankQuickTalents [data-rmetric]').forEach(b=>{
      b.classList.toggle('active',b.dataset.rmetric===rankMetric);
    });
    const sel=byId('modRankAbilitySelect');
    if(rankMetric.startsWith('ab:')&&[...sel.options].some(o=>o.value===rankMetric))sel.value=rankMetric;
    else sel.value='';
  }

  function renderRankList(){
    if(rankScope==='hist'&&!histFullRankCache){ensureHistRankCache(()=>{renderRankAbilitySelect();renderRankList();});return;}
    renderRankAbilitySelect();
    syncRankMetricChips();
    const isAb=rankMetric.startsWith('ab:');
    const abIdx=isAb?Number(rankMetric.slice(3)):-1;
    const isScore=rankMetric==='core:score',isLife=rankMetric==='core:life';
    const attrIdx=rankMetric.startsWith('core:attr')?Number(rankMetric.slice(9)):-1;
    let rows=[];
    if(rankScope==='mine'){
      for(const k of save.keys){
        const st=collectionStats(k);
        if(isAb){
          const found=st.tags?.find(t=>t[0]===abIdx);
          if(found)rows.push({key:k,tier:st.tier,score:st.score??0,val:found[1],abTier:found[2]});
        }else if(isScore){
          rows.push({key:k,tier:st.tier,score:st.score??0,val:st.score??0});
        }else if(isLife){
          const life=st.values[6];
          if(life>=0)rows.push({key:k,tier:st.tier,score:st.score??0,val:life});
        }else{
          rows.push({key:k,tier:st.tier,score:st.score??0,val:st.values[attrIdx]??0});
        }
      }
    }else{
      for(const item of histFullRankCache){
        if(isAb){
          const found=item.tags.find(t=>t[0]===abIdx);
          if(found)rows.push({...item,val:found[1],abTier:found[2]});
        }else if(isScore){
          rows.push({...item,val:item.score});
        }else if(isLife){
          if(item.life!==null&&item.life>=0)rows.push({...item,val:item.life});
        }else{
          rows.push({...item,val:item.values[attrIdx]??0});
        }
      }
    }
    if(isAb)rows.sort((a,b)=>(a.val-b.val)||(b.score-a.score));
    else rows.sort((a,b)=>(b.val-a.val)||(b.score-a.score));

    const label=metricLabel();
    byId('modRankStatus').textContent=`${rankScope==='mine'?'我的图鉴':'全库名人'} ·「${label}」共 ${rows.length} 条上榜`;
    const vis=rows.slice(0,rankShown);
    const ownedIds=rankScope==='hist'?ownedIdSet():null;
    const el=byId('modRankList');
    let out=vis.length?vis.map((r,idx)=>{
      const rankNum=idx+1;
      const topCls=rankNum===1?'top1':rankNum===2?'top2':rankNum===3?'top3':'';
      let dispName=r.name,dispSub='',dispGrade=RARITIES[r.tier].key,dispScore=r.score;
      if(rankScope==='mine'){
        const p=loadCollectedPerson(r.key);
        dispName=nameOf(p);dispScore=p.score;
        dispSub=[p.role,p.birthplace||p.country,calendar(p.year)].filter(Boolean).join(' · ');
      }else{
        dispSub=[r.role,r.country].filter(Boolean).join(' · ');
      }
      let metricTxt='';
      if(isAb){
        const tName=RARITIES[r.abTier??0].key;
        metricTxt=`${label} 第 ${number(r.val)} 名 (${tName})`;
      }else if(isLife){
        metricTxt=formatAge(r.val);
      }else if(isScore){
        metricTxt=`${r.val} 分`;
      }else{
        metricTxt=`${label} ${r.val}`;
      }
      const owned=ownedIds?ownedIds.has(r.id):false;
      const collectBtn=rankScope==='hist'?`<button type="button" class="mod-chip active" data-rcollect="${r.id}">${owned?'已收录':'收入图鉴'}</button>`:'';
      return `<div class="mod-hrow">
        <div class="mod-hrow-main" data-ropen="${rankScope==='mine'?safe(r.key):String(r.id)}" style="cursor:pointer">
          <span class="mod-rank-num ${topCls}">#${rankNum}</span>
          <span class="mod-tier-tag mod-tier-${dispGrade}">${dispGrade} · ${dispScore}</span>
          <div class="mod-hrow-info">
            <div class="mod-hrow-title"><span>${safe(dispName)}</span>${owned?'<span class="mod-owned-tag">已收录</span>':''}</div>
            <div class="mod-hrow-sub">${safe(dispSub)}</div>
          </div>
          <span class="mod-rank-metric">${safe(metricTxt)}</span>
        </div>
        ${collectBtn?`<div class="mod-hrow-actions">${collectBtn}</div>`:''}
      </div>`;
    }).join(''):`<p class="mod-hint" style="text-align:center;padding:24px 0">${rankScope==='mine'?'你的图鉴中暂无拥有该能力的卡片（可切换到「全库历史名人榜」查看）':'暂无符合条件的历史人物'}</p>`;
    if(rows.length>rankShown){
      out+=`<div class="mod-load-more-wrap"><button type="button" class="mod-btn" id="modRankMore">加载更多（已显示 ${vis.length} / ${rows.length}）</button></div>`;
    }
    el.innerHTML=out;
  }

  function openRankModal(){
    byId('modPanelModal').hidden=true;
    rankShown=60;
    byId('modRankModal').hidden=false;
    renderRankList();
  }

  byId('modRankScopeRow').addEventListener('click',e=>{
    const btn=e.target.closest('[data-rscope]');if(!btn)return;
    rankScope=btn.dataset.rscope;rankShown=60;
    byId('modRankScopeRow').querySelectorAll('[data-rscope]').forEach(b=>b.classList.toggle('active',b===btn));
    renderRankList();
  });
  byId('modRankCoreRow').addEventListener('click',e=>{
    const btn=e.target.closest('[data-rmetric]');if(!btn)return;
    rankMetric=btn.dataset.rmetric;rankShown=60;renderRankList();
  });
  byId('modRankQuickTalents').addEventListener('click',e=>{
    const btn=e.target.closest('[data-rmetric]');if(!btn)return;
    rankMetric=btn.dataset.rmetric;rankShown=60;renderRankList();
  });
  let rAbTimer=0;
  byId('modRankAbilitySearch').addEventListener('input',()=>{clearTimeout(rAbTimer);rAbTimer=setTimeout(renderRankAbilitySelect,120);});
  byId('modRankAbilitySelect').addEventListener('change',e=>{
    if(!e.target.value)return;
    rankMetric=e.target.value;rankShown=60;renderRankList();
  });
  byId('modRankList').addEventListener('click',e=>{
    if(e.target.closest('#modRankMore')){rankShown+=60;renderRankList();return;}
    const cl=e.target.closest('[data-rcollect]');
    if(cl){collectHistoricalById(Number(cl.dataset.rcollect));renderRankList();return;}
    const op=e.target.closest('[data-ropen]');
    if(op){
      const val=op.dataset.ropen;
      const p=rankScope==='mine'?loadCollectedPerson(val):getPeakHistoricalCard(Number(val));
      returnModalId='modRankModal';
      byId('modRankModal').hidden=true;
      renderPerson(p,'binder',false);
    }
  });
  byId('modQuickRank').addEventListener('click',openRankModal);
  byId('binderOpenRank').addEventListener('click',openRankModal);
  byId('modPanelOpenRank').addEventListener('click',openRankModal);
  byId('modRankClose').addEventListener('click',()=>closeOverlayModal('modRankModal'));
  byId('modRankDone').addEventListener('click',()=>closeOverlayModal('modRankModal'));
  byId('modRankModal').addEventListener('click',e=>{if(e.target===byId('modRankModal'))closeOverlayModal('modRankModal');});
})();
"""


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    src_path = base_dir / "original.html"
    out_path = base_dir / "index.html"

    html = src_path.read_text(encoding="utf-8")

    # 1. Strip Google Ads & GTM for clean offline use + update title
    ads_pattern = re.compile(
        r'<script async src="https://pagead2\.googlesyndication\.com/.*?'
        r'<!-- End Google Tag Manager -->\r?\n',
        re.S,
    )
    html, ads_n = ads_pattern.subn("", html, count=1)
    assert ads_n == 1, f"Expected 1 ads/GTM block, got {ads_n}"

    html = replace_once(
        html,
        "<title>1 in 100 Billion</title>",
        "<title>1 in 100 Billion · 百连魔改版</title>",
        "title",
    )

    # 2. Inject Mod CSS & HTML UI Skeleton
    html = replace_once(html, "</style>", MOD_CSS + "\n</style>", "mod_css")

    html = replace_once(
        html,
        '<button type="button" class="base-batch" id="baseBatchButton" hidden>基础包连抽</button>',
        '<button type="button" class="base-batch" id="baseBatchButton" hidden>基础包连抽</button>\n'
        '    <div class="mod-quick-bar" id="modQuickBar">'
        '<button type="button" class="mod-qbtn" id="modPull10">十连抽</button>'
        '<button type="button" class="mod-qbtn gold" id="modPull100">一键百连</button>'
        '<button type="button" class="mod-qbtn gold" id="modPull10000">一键万连</button>'
        '<button type="button" class="mod-qbtn" id="modQuickSearch">🔍 查名人</button>'
        '<button type="button" class="mod-qbtn" id="modQuickRank">🏆 能力榜</button>'
        '<button type="button" class="mod-qbtn" id="modOpenBtn">⚙ 面板</button>'
        "</div>",
        "quick_bar",
    )

    html = replace_once(
        html,
        '<div class="tier-filter" id="tierFilter"></div>',
        '<div class="mod-binder-search" id="binderSearchWrap">'
        '<input type="search" id="binderSearchInput" class="mod-search-input" placeholder="搜索已收录卡片（姓名 / 职业 / 地区）..." autocomplete="off">'
        '<button type="button" class="mod-chip" id="binderSearchClear" hidden>清除</button>'
        '<button type="button" class="mod-chip" id="binderOpenGlobalSearch">🔍 查全库名人</button>'
        '<button type="button" class="mod-chip" id="binderOpenRank">🏆 能力排行</button>'
        '</div>\n    <div class="tier-filter" id="tierFilter"></div>',
        "binder_search_bar",
    )

    html = replace_once(
        html,
        '<div class="market-bar"><p class="market-timer" id="marketTimer"></p></div>',
        '<div class="market-bar"><p class="market-timer" id="marketTimer"></p>'
        '<div class="mod-market-tools">'
        '<button type="button" class="mod-mbtn" id="modRefreshShelf">立即刷新货架</button>'
        '<button type="button" class="mod-mbtn gold" id="modClaimAllPacks">一键领全种类卡包</button>'
        "</div></div>",
        "market_tools",
    )

    html = replace_once(html, "</dialog>\n<script>\n(()=>{", "</dialog>\n" + MOD_BODY_HTML + "\n<script>\n(()=>{", "mod_body")

    # 3. Mod Config + Probability Overrides + Performance Caches
    html = replace_once(
        html,
        "function applyLevel(){BASE_CARD_WEIGHTS.splice(0,5,...levelWeights(save.level.lv));}\nsave.level??={lv:1,charge:0};\napplyLevel();",
        "const MOD_CFG_STORE='100bcards-mod-cfg-v1';\n"
        "const MOD_DEFAULT_CFG={customOdds:false,weights:[62,31,6,0.9,0.1],overrideAllPacks:true,infinitePacks:true,lowPower:true,batchCount:100};\n"
        "function loadModCfg(){\n"
        "  try{\n"
        "    const r=JSON.parse(localStorage.getItem(MOD_CFG_STORE)||'null');\n"
        "    if(!r||typeof r!=='object')return {...MOD_DEFAULT_CFG,weights:MOD_DEFAULT_CFG.weights.slice()};\n"
        "    const w=Array.isArray(r.weights)&&r.weights.length===5?r.weights.map(v=>Math.max(0,Number(v)||0)):MOD_DEFAULT_CFG.weights.slice();\n"
        "    return {customOdds:Boolean(r.customOdds),weights:w.some(v=>v>0)?w:MOD_DEFAULT_CFG.weights.slice(),overrideAllPacks:r.overrideAllPacks!==false,infinitePacks:r.infinitePacks!==false,lowPower:r.lowPower!==false,batchCount:Math.max(1,Math.min(10000,Math.floor(Number(r.batchCount)||100)))};\n"
        "  }catch{return {...MOD_DEFAULT_CFG,weights:MOD_DEFAULT_CFG.weights.slice()};}\n"
        "}\n"
        "let modCfg=loadModCfg();\n"
        "let multiPullRunning=false,modRecentNames=null,binderQuery='';\n"
        "const binderSearchMemo=new Map();\n"
        "let ownedKeySet=null,ownedKeyRef=null,ownedKeyLen=-1;\n"
        "function getOwnedSet(){\n"
        "  if(ownedKeyRef!==save.keys||ownedKeyLen!==save.keys.length){\n"
        "    ownedKeySet=new Set(save.keys);\n"
        "    ownedKeyRef=save.keys;\n"
        "    ownedKeyLen=save.keys.length;\n"
        "  }\n"
        "  return ownedKeySet;\n"
        "}\n"
        "function saveModCfg(){try{localStorage.setItem(MOD_CFG_STORE,JSON.stringify(modCfg));}catch{}}\n"
        "function applyLevel(){\n"
        "  if(modCfg.customOdds&&modCfg.weights.some(w=>w>0)){\n"
        "    BASE_CARD_WEIGHTS.splice(0,5,...modCfg.weights.map(w=>Math.max(0,Number(w)||0)));\n"
        "  }else{\n"
        "    BASE_CARD_WEIGHTS.splice(0,5,...levelWeights(save.level.lv));\n"
        "  }\n"
        "}\n"
        "save.level??={lv:1,charge:0};\n"
        "applyLevel();\n"
        "if(modCfg.infinitePacks&&!(save.packs[BASIC_PACK]>0)){save.packs[BASIC_PACK]=99;}",
        "mod_cfg_applyLevel",
    )

    html = replace_once(
        html,
        "function ownedHistoricalStages(keys){\n"
        "  return new Set(Array.isArray(keys)?keys.filter(validKey):[]);\n"
        "}",
        "function ownedHistoricalStages(keys){\n"
        "  return keys===save.keys?getOwnedSet():new Set(Array.isArray(keys)?keys.filter(validKey):[]);\n"
        "}",
        "ownedHistoricalStages_cache",
    )

    html = replace_once(
        html,
        "  for(let i=0,tried=0;i<8000&&tried<480;i++){",
        "  for(let i=0,tried=0;i<(multiPullRunning?600:8000)&&tried<(multiPullRunning?60:480);i++){",
        "drawDramaticPack_cap_loop",
    )

    html = replace_once(
        html,
        "  const f=kind.filter,owned=ownedHistoricalStages(save.keys),fits=p=>!f.test||f.test(p),tries=f.test||f.age?9000:60000;",
        "  const f=kind.filter,owned=ownedHistoricalStages(save.keys),fits=p=>!f.test||f.test(p),tries=multiPullRunning?1200:(f.test||f.age?9000:60000);",
        "drawFiltered_cap_loop",
    )

    html = replace_once(
        html,
        "function packFrame(now){\n"
        "  pack3d.raf=0;\n"
        "  if(screen!=='home'||document.hidden)return;",
        "function packFrame(now){\n"
        "  pack3d.raf=0;\n"
        "  if(screen!=='home'||document.hidden)return;\n"
        "  if(modCfg.lowPower&&((!byId('modPanelModal')?.hidden)||(!byId('multiPullModal')?.hidden)||(!byId('modProgressModal')?.hidden)||(!byId('modSearchModal')?.hidden)||(!byId('modRankModal')?.hidden)))return;",
        "packFrame_modal_pause",
    )

    html = replace_once(
        html,
        "  if(!motion.matches||progress>0||motes.length||pack3d.face>.01&&pack3d.face<.99)pack3d.raf=requestAnimationFrame(packFrame);",
        "  if(modCfg.lowPower&&idle&&now-pack3d.active>1200)return;\n"
        "  if(!motion.matches||progress>0||motes.length||pack3d.face>.01&&pack3d.face<.99)pack3d.raf=requestAnimationFrame(packFrame);",
        "packFrame_idle_pause",
    )

    html = replace_once(
        html,
        "function emit(x,y,count,{colors,angle=-Math.PI/2,spread=Math.PI,speed=[80,400],life=[.5,1.2],size=[1.5,4],gravity=420,drag=2,delay=0,jitter=0,confetti=false}){\n"
        "  if(motion.matches||document.hidden)return;",
        "function emit(x,y,count,{colors,angle=-Math.PI/2,spread=Math.PI,speed=[80,400],life=[.5,1.2],size=[1.5,4],gravity=420,drag=2,delay=0,jitter=0,confetti=false}){\n"
        "  if(motion.matches||document.hidden||modCfg.lowPower)return;",
        "emit_low_power",
    )

    html = replace_once(
        html,
        "function collectCard(who,queue){\n"
        "  const key=personKey(who);\n"
        "  if(!save.keys.includes(key))save.keys.push(key);\n"
        "  save.wishHistory=rememberWish(save.wishHistory,who.wishId);\n"
        "  if(who.wishId&&who.wishId!==loadPerson(key).wishId)save.cardWishes[key]=who.wishId;\n"
        "  else delete save.cardWishes[key];\n"
        "  save.drama=advanceDrama(save.drama,who,queue);\n"
        "}",
        "function collectCard(who,queue){\n"
        "  const key=personKey(who);\n"
        "  const owned=getOwnedSet();\n"
        "  if(!owned.has(key)){save.keys.push(key);owned.add(key);ownedKeyLen=save.keys.length;}\n"
        "  save.wishHistory=rememberWish(save.wishHistory,who.wishId);\n"
        "  if(!multiPullRunning){\n"
        "    if(who.wishId&&who.wishId!==loadPerson(key).wishId)save.cardWishes[key]=who.wishId;\n"
        "    else delete save.cardWishes[key];\n"
        "  }\n"
        "  save.drama=advanceDrama(save.drama,who,queue);\n"
        "}",
        "collectCard_fast",
    )

    html = replace_once(
        html,
        "  const pool=rng()<kind.famous.urChance?ur:regular;",
        "  const sumBase=BASE_CARD_WEIGHTS.reduce((a,b)=>a+b,0);\n"
        "  const urProb=(modCfg.customOdds&&modCfg.overrideAllPacks&&sumBase>0)?(BASE_CARD_WEIGHTS[4]/sumBase):kind.famous.urChance;\n"
        "  const pool=(urProb>=1||(urProb>0&&rng()<urProb))?ur:regular;",
        "drawFamousPack_odds",
    )

    html = replace_once(
        html,
        "  if(!reserve.length){\n"
        "    if(tier===4&&keepUR)return {person:drawPityUR(owned,groups),queue};\n"
        "    return drawDramaticPack(state,seenWishes,weights.map((w,i)=>i<tier?w:0),recentNames,owned,groups);\n"
        "  }",
        "  if(!reserve.length){\n"
        "    if(tier===4&&keepUR)return {person:drawPityUR(owned,groups),queue};\n"
        "    if(modCfg.customOdds&&!weights.slice(0,tier).some(w=>w>0)){\n"
        "      const allPool=REGIONAL_RESERVES[tier].flatMap(lists=>lists.flat());\n"
        "      if(allPool.length)return {person:availableWish(loadPerson(allPool[Math.floor(Math.random()*allPool.length)]),seen),queue};\n"
        "      if(tier===4)return {person:drawPityUR(new Set(),groups),queue};\n"
        "      const fb=drawTierCandidate(tier,undefined,new Set());\n"
        "      if(fb)return {person:availableWish(fb,seen),queue};\n"
        "    }\n"
        "    return drawDramaticPack(state,seenWishes,weights.map((w,i)=>i<tier?w:0),recentNames,owned,groups);\n"
        "  }",
        "drawDramaticPack_no_reserve",
    )

    html = replace_once(
        html,
        "    if(tier>1&&!(tier===4&&keepUR))return drawDramaticPack(state,seenWishes,weights.map((w,i)=>i<tier?w:0),recentNames,owned,groups);",
        "    if(tier>1&&!(tier===4&&keepUR)&&!(modCfg.customOdds&&!weights.slice(0,tier).some(w=>w>0)))return drawDramaticPack(state,seenWishes,weights.map((w,i)=>i<tier?w:0),recentNames,owned,groups);",
        "drawDramaticPack_no_drama_downgrade",
    )

    html = replace_once(
        html,
        "  return fallback??drawPerson(11451419198);",
        "  if(!fallback&&pool.length){const {identity,start,span}=pool[offset][1];const p=snapshot(identity,start+Math.floor(Math.random()*span));if(p.tier===4)fallback=p;}\n"
        "  return fallback??drawPerson(11451419198);",
        "drawPityUR_fallback",
    )

    html = replace_once(
        html,
        "    if(!kind.weights.slice(0,tier).some(Boolean))break; // no lower tier is allowed in this pack",
        "    if(!(modCfg.customOdds?weights:kind.weights).slice(0,tier).some(Boolean))break; // no lower tier is allowed in this pack",
        "drawFiltered_tier_break",
    )

    html = replace_once(
        html,
        "  const baseWeights=pityWeights(kind.weights),weights=urPityWeights(baseWeights,lv);\n"
        "  const keepUR=weights!==baseWeights;\n"
        "  if(kind.filter)return {person:availableWish(drawFiltered(kind,weights,lv,keepUR),new Set(save.wishHistory)),queue:state.queue.slice()};\n"
        "  const recentNames=new Set(save.keys.slice(-99).map(item=>identityOf(Number(item.split(':')[0])).name));\n"
        "  if(!save.draws&&!save.keys.length){ // a new player's very first card is always an N",
        "  const baseWeights=modCfg.customOdds?(modCfg.overrideAllPacks?BASE_CARD_WEIGHTS.slice():kind.weights.slice()):pityWeights(kind.weights);\n"
        "  const weights=modCfg.customOdds?baseWeights:urPityWeights(baseWeights,lv);\n"
        "  const keepUR=modCfg.customOdds?true:(weights!==baseWeights);\n"
        "  if(kind.filter)return {person:availableWish(drawFiltered(kind,weights,lv,keepUR),new Set(save.wishHistory)),queue:state.queue.slice()};\n"
        "  const recentNames=(multiPullRunning&&modRecentNames)?modRecentNames:new Set(save.keys.slice(-99).map(item=>identityOf(Number(item.split(':')[0])).name));\n"
        "  if(!modCfg.customOdds&&!save.draws&&!save.keys.length){ // a new player's very first card is always an N",
        "drawFromPack_override",
    )

    html = replace_once(
        html,
        "        if(!save.keys.includes(personKey(person))){choices.push(person);break;}",
        "        if(!getOwnedSet().has(personKey(person))){choices.push(person);break;}",
        "drawFromPack_prehistoric_owned",
    )

    html = replace_once(
        html,
        "function showOdds(){\n"
        "  const weights=levelWeights(save.level.lv);\n"
        "  sfx('nav');\n"
        "  openDialog('抽卡几率',`<p class=\"odds-sub\">升级后提升</p><div class=\"odds\">${RARITIES.map((r,i)=>`<div class=\"odds-row\"><span class=\"rarity ${r.key}\">${r.key}</span><b>${oddsPct(weights,i)}</b></div>`).join('')}</div><p class=\"odds-note\">注意：清理浏览器记录可能会导致游戏进度丢失！</p>`);\n"
        "}",
        "function showOdds(){\n"
        "  const custom=modCfg.customOdds&&modCfg.weights.some(w=>w>0);\n"
        "  const weights=custom?BASE_CARD_WEIGHTS.slice():levelWeights(save.level.lv);\n"
        "  sfx('nav');\n"
        "  openDialog('抽卡几率',`<p class=\"odds-sub\">${custom?'当前使用自定义概率（可在魔改面板调整）':'升级后提升'}</p><div class=\"odds\">${RARITIES.map((r,i)=>`<div class=\"odds-row\"><span class=\"rarity ${r.key}\">${r.key}</span><b>${oddsPct(weights,i)}</b></div>`).join('')}</div><p class=\"odds-note\">注意：清理浏览器记录可能会导致游戏进度丢失！</p>`);\n"
        "}",
        "showOdds",
    )

    # 4. Infinite Packs, Zero-Cooldown Market, Native Batch Unlock
    html = replace_once(
        html,
        "const baseBatchButton=byId('baseBatchButton'),BATCH_UNLOCK_LEVEL=20;\n"
        "const canBatchOpen=()=>save.level.lv>=BATCH_UNLOCK_LEVEL&&save.currentPack===BASIC_PACK&&shownCount(BASIC_PACK)>0;",
        "const baseBatchButton=byId('baseBatchButton'),BATCH_UNLOCK_LEVEL=1;\n"
        "const canBatchOpen=()=>save.level.lv>=BATCH_UNLOCK_LEVEL&&!namePackKind()&&(modCfg.infinitePacks||shownCount(save.currentPack)>0);",
        "unlock_native_batch",
    )

    html = replace_once(
        html,
        "  if(save.packs[packKey]){save.packs[packKey]--;if(!save.packs[packKey]){delete save.packs[packKey];save.currentPack=ownedPacks()[0]??'base:1';}}",
        "  if(!modCfg.infinitePacks&&save.packs[packKey]){save.packs[packKey]--;if(!save.packs[packKey]){delete save.packs[packKey];save.currentPack=ownedPacks()[0]??'base:1';}}",
        "collectPendingPack_infinite",
    )

    html = replace_once(
        html,
        "  batchOpening=(save.packs[BASIC_PACK]??0)>0;",
        "  batchOpening=modCfg.infinitePacks||(save.packs[save.currentPack]??0)>0;",
        "showBatchCard_infinite",
    )

    html = replace_once(
        html,
        "  if(save.currentPack!==BASIC_PACK||!hasPack()){stopBaseBatch();return;}\n"
        "  try{\n"
        "    createPending();\n"
        "    if(!pending||save.pending?.pack!==BASIC_PACK){stopBaseBatch();return;}",
        "  if(namePackKind()||(!modCfg.infinitePacks&&!hasPack())){stopBaseBatch();return;}\n"
        "  try{\n"
        "    createPending();\n"
        "    if(!pending||save.pending?.pack!==save.currentPack){stopBaseBatch();return;}",
        "advanceBaseBatch_anypack",
    )

    html = replace_once(
        html,
        "const packCountLabel=key=>'×'+shownCount(key);",
        "const packCountLabel=key=>modCfg.infinitePacks?'×∞':('×'+shownCount(key));",
        "packCountLabel",
    )

    html = replace_once(
        html,
        "  const key=save.currentPack,total=shownCount(key),chip=byId('pileCount');\n"
        "  chip.hidden=false;if(chip.textContent!=='×'+total)chip.textContent='×'+total;stage.classList.toggle('no-packs',total<1);",
        "  const key=save.currentPack,total=shownCount(key),chip=byId('pileCount'),lbl=modCfg.infinitePacks?'×∞':('×'+total);\n"
        "  chip.hidden=false;if(chip.textContent!==lbl)chip.textContent=lbl;stage.classList.toggle('no-packs',!modCfg.infinitePacks&&total<1);",
        "renderPile",
    )

    html = replace_once(
        html,
        "const goldTaken=m=>save.level.lv<goldNeed(m);\n"
        "// five basic packs, taken again five minutes after each claim\n"
        "const BASE_GIFT=BASIC_PACK,BASE_GIFT_N=5,BASE_CD=5*60*1000;\n"
        "const baseLeft=m=>Math.max(0,(m.baseAt??0)+BASE_CD-Date.now());",
        "const goldTaken=m=>modCfg.infinitePacks?false:save.level.lv<goldNeed(m);\n"
        "// five basic packs, taken again five minutes after each claim\n"
        "const BASE_GIFT=BASIC_PACK,BASE_GIFT_N=5,BASE_CD=5*60*1000;\n"
        "const baseLeft=m=>modCfg.infinitePacks?0:Math.max(0,(m.baseAt??0)+BASE_CD-Date.now());",
        "market_zero_cd",
    )

    html = replace_once(
        html,
        "function claimGoldPack(button,state){\n"
        "  if(goldTaken(state))return;\n"
        "  state.goldClaimLevel=goldNeed(state);\n"
        "  save.packs[MARKET_FREE]=(save.packs[MARKET_FREE]??0)+1;\n"
        "  storeSave();sfx('claim');trophyBump('market');\n"
        "  const offer=animateMarketClaim(button,SHELF_TIER.gold);\n"
        "  button.disabled=true;\n"
        "  byId('freeTimer').textContent=goldNeed(state)+'级可免费领取';\n"
        "  setTimeout(()=>{\n"
        "    offer.classList.remove('claiming');\n"
        "    const locked=goldTaken(state);\n"
        "    offer.classList.toggle('locked',locked);\n"
        "    button.disabled=locked;\n"
        "  },520);\n"
        "  updateMarketDot();\n"
        "}",
        "function claimGoldPack(button,state){\n"
        "  if(goldTaken(state))return;\n"
        "  if(!modCfg.infinitePacks)state.goldClaimLevel=goldNeed(state);\n"
        "  save.packs[MARKET_FREE]=(save.packs[MARKET_FREE]??0)+1;\n"
        "  storeSave();sfx('claim');trophyBump('market');\n"
        "  const offer=animateMarketClaim(button,SHELF_TIER.gold);\n"
        "  if(!modCfg.infinitePacks)button.disabled=true;\n"
        "  byId('freeTimer').textContent=modCfg.infinitePacks?'免冷却无限领':(goldNeed(state)+'级可免费领取');\n"
        "  setTimeout(()=>{\n"
        "    offer.classList.remove('claiming');\n"
        "    const locked=goldTaken(state);\n"
        "    offer.classList.toggle('locked',locked);\n"
        "    button.disabled=locked;\n"
        "  },520);\n"
        "  updateMarketDot();\n"
        "}",
        "claimGoldPack_infinite",
    )

    html = replace_once(
        html,
        "  if('base' in button.dataset){\n"
        "    if(baseLeft(state))return;\n"
        "    state.baseAt=Date.now();save.packs[BASE_GIFT]=(save.packs[BASE_GIFT]??0)+BASE_GIFT_N;\n"
        "    storeSave();sfx('claim');trophyBump('market');\n"
        "    const offer=animateMarketClaim(button,0);\n"
        "    button.disabled=true;button.textContent='已领取';\n"
        "    setTimeout(()=>{offer.classList.add('taken');tickMarket();},520);\n"
        "    updateMarketDot();return;\n"
        "  }\n"
        "  // The button may still represent the old shelf if a timer was delayed in the background.\n"
        "  if(button.closest('#marketGrid').dataset.slot!==state.slot){renderMarket(state);return;}\n"
        "  const i=Number(button.dataset.claim),key=state.offers[i];\n"
        "  if(!key||state.claimed.includes(i))return;\n"
        "  state.claimed.push(i);\n"
        "  const k=key.split(':')[0];\n"
        "  // Remember claimed name packs for saves carried back to the ad-supported build.\n"
        "  if((k==='past'||k==='namesake')&&!save.freeUsed.includes(k))save.freeUsed.push(k);\n"
        "  save.packs[key]=(save.packs[key]??0)+1;\n"
        "  storeSave();sfx('claim');trophyBump('market');\n"
        "  const offer=animateMarketClaim(button,SHELF_TIER[shelfOf(key)]??0);\n"
        "  button.disabled=true;button.textContent='已领取';setTimeout(()=>offer.classList.add('taken'),520);",
        "  if('base' in button.dataset){\n"
        "    if(baseLeft(state))return;\n"
        "    if(!modCfg.infinitePacks)state.baseAt=Date.now();\n"
        "    save.packs[BASE_GIFT]=(save.packs[BASE_GIFT]??0)+BASE_GIFT_N;\n"
        "    storeSave();sfx('claim');trophyBump('market');\n"
        "    const offer=animateMarketClaim(button,0);\n"
        "    if(!modCfg.infinitePacks){button.disabled=true;button.textContent='已领取';}\n"
        "    setTimeout(()=>{offer.classList.remove('claiming');if(!modCfg.infinitePacks)offer.classList.add('taken');tickMarket();},520);\n"
        "    updateMarketDot();return;\n"
        "  }\n"
        "  // The button may still represent the old shelf if a timer was delayed in the background.\n"
        "  if(button.closest('#marketGrid').dataset.slot!==state.slot){renderMarket(state);return;}\n"
        "  const i=Number(button.dataset.claim),key=state.offers[i];\n"
        "  if(!key||(!modCfg.infinitePacks&&state.claimed.includes(i)))return;\n"
        "  if(!modCfg.infinitePacks)state.claimed.push(i);\n"
        "  const k=key.split(':')[0];\n"
        "  // Remember claimed name packs for saves carried back to the ad-supported build.\n"
        "  if((k==='past'||k==='namesake')&&!save.freeUsed.includes(k))save.freeUsed.push(k);\n"
        "  save.packs[key]=(save.packs[key]??0)+1;\n"
        "  storeSave();sfx('claim');trophyBump('market');\n"
        "  const offer=animateMarketClaim(button,SHELF_TIER[shelfOf(key)]??0);\n"
        "  if(!modCfg.infinitePacks){button.disabled=true;button.textContent='已领取';}\n"
        "  setTimeout(()=>{offer.classList.remove('claiming');if(!modCfg.infinitePacks)offer.classList.add('taken');},520);",
        "marketView_click_infinite",
    )

    # 5. collectionStats, renderBinder search, resultBack return-to-modal, & append Mod JS
    html = replace_once(
        html,
        "function collectionStats(key){\n"
        "  if(!binderStats.has(key)){\n"
        "    const p=loadPerson(key);\n"
        "    binderStats.set(key,{tier:p.tier,values:[...p.attributes.map(stat=>stat.score),p.life??-1]});\n"
        "  }\n"
        "  return binderStats.get(key);\n"
        "}",
        "function collectionStats(key){\n"
        "  if(!binderStats.has(key)){\n"
        "    const p=loadPerson(key);\n"
        "    binderStats.set(key,{tier:p.tier,score:p.score,values:[...p.attributes.map(stat=>stat.score),p.life??-1],tags:p.tags.map(t=>[t.i,t.rank,t.tier])});\n"
        "  }\n"
        "  return binderStats.get(key);\n"
        "}",
        "collectionStats_extend",
    )

    html = replace_once(
        html,
        "  if(binderTier!==null)keys=keys.filter(key=>keyTier(key)===binderTier);",
        "  if(binderTier!==null)keys=keys.filter(key=>keyTier(key)===binderTier);\n"
        "  if(binderQuery){const q=binderQuery;keys=keys.filter(key=>binderSearchText(key).includes(q));}",
        "renderBinder_search_filter",
    )

    html = replace_once(
        html,
        "    list.innerHTML=`<p class=\"empty\">${binderFilter?'暂无收藏':'暂无卡片'}</p>`;",
        "    list.innerHTML=`<p class=\"empty\">${binderQuery?('未找到匹配「'+safe(binderQuery)+'」的卡片'):(binderFilter?'暂无收藏':'暂无卡片')}</p>`;",
        "renderBinder_search_empty",
    )

    html = replace_once(
        html,
        "byId('resultBack').addEventListener('click',()=>{sfx('nav');resultSource==='binder'?showBinder():prepareNext();});",
        "byId('resultBack').addEventListener('click',()=>{sfx('nav');if(returnModalId){const mm=byId(returnModalId);returnModalId=null;if(mm){mm.hidden=false;return;}}resultSource==='binder'?showBinder():prepareNext();});",
        "resultBack_handler",
    )

    html = replace_once(
        html,
        "  const shown=[['marketButton',2],['giftButton',3]].map(",
        "  const shown=[['marketButton',modCfg.infinitePacks?1:2],['giftButton',3]].map(",
        "unlock_market_lv1",
    )

    html = replace_once(
        html,
        "window.requestIdleCallback?.(prepareCardBackArt);",
        MOD_JS_CORE + "\nwindow.requestIdleCallback?.(prepareCardBackArt);",
        "mod_js_core",
    )

    out_path.write_text(html, encoding="utf-8")
    print(f"Successfully built {out_path} ({len(html)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
