const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'web', 'web.html'), 'utf8');
const controller = fs.readFileSync(path.join(__dirname, '..', 'web', 'review_controls.js'), 'utf8');
const start = html.slice(html.indexOf('async function uploadProject('), html.indexOf('function list('));
const home = 'http://127.0.0.1:8088/';
const firstId = 'a'.repeat(32);
const secondId = 'b'.repeat(32);
const flush = () => new Promise(resolve => setImmediate(resolve));

function element(id = '', dataset = {}) {
    const classes = new Set();
    const attributes = new Map();
    return {id, dataset, style: {}, scrollTop: 0, scrollHeight: 0, clientHeight: 0,
        classList: {has: name => classes.has(name), remove: name => classes.delete(name),
            toggle(name, state) { if (state) classes.add(name); else classes.delete(name); }},
        setAttribute: (name, value) => attributes.set(name, value),
        removeAttribute: name => attributes.delete(name),
        getAttribute: name => attributes.get(name),
        addEventListener(name, callback) { this[name] = callback; },
        replaceChildren() { this.innerHTML = ''; },
        insertAdjacentHTML(position, html) { this.innerHTML = (this.innerHTML || '') + html; },
        get firstElementChild() {
            return {remove: () => { this.innerHTML = this.innerHTML.replace(/^<li\b[\s\S]*?<\/li>/, ''); }};
        },
        close() {}, focus() {},
    };
}

function fixture(url = home) {
    const elements = new Map(Array.from(html.matchAll(/\bid="([^"]+)"/g), ([, id]) => ['#' + id, element(id)]));
    elements.set('.shell', element());
    elements.set('[data-nav="history"]', element());
    const $ = key => { assert.ok(elements.has(key), 'Missing control ' + key); return elements.get(key); };
    const sections = ['findings', 'advice', 'architecture', 'activity', 'raw'];
    const tabs = Array.from(html.matchAll(/<button class="tab" data-tab="([^"]+)"/g),
        ([, tab]) => element('', {tab}));
    const selections = new Map([
        ['.view', ['workspace', 'history', 'settings'].map(id => $('#' + id))],
        ['#reportSurface .section', sections.map(id => $('#' + id))],
        ['[data-tab]', tabs], ['#reportSurface details', []], ['[name=followAttribute]', []],
        ['[name=qualityAttribute]:checked', [{value: 'testability'}, {value: 'security'}]],
    ]);
    let currentURL = new URL(url);
    const requests = [], listeners = {}, timers = new Map();
    let historyRequests = 0, timerId = 0;
    const stack = [];
    const history = {
        state: null,
        pushState(state, title, next) {
            stack.push([currentURL, this.state]);
            this.replaceState(state, title, next);
        },
        replaceState(state, title, next) { currentURL = new URL(next); this.state = state; },
        back() {
            [currentURL, this.state] = stack.pop();
            listeners.popstate();
        },
    };
    const context = vm.createContext({
        $, $$: key => selections.get(key), reviewId: null, current: null, selected: null,
        ATTR: {testability: '可测试性', security: '防护性'}, STATUS: {WAITING_INPUT: '等待人工处理'},
        escape: String, list: () => '', render() {}, closeSelectMenu() {}, showSettings() {}, toast() {},
        loadHistory() { historyRequests++; },
        api(route, data, signal) {
            return new Promise((resolve, reject) => requests.push({route, data, signal, resolve, reject}));
        },
        document: {body: element(), createElement: () => element()},
        window: {history, addEventListener(name, listener) { listeners[name] = listener; }},
        location: {get href() { return currentURL.href; }, get search() { return currentURL.search; }},
        sessionStorage: {getItem: () => null, setItem() {}},
        AbortController, URL, URLSearchParams, Event, btoa,
        setTimeout(callback, delay) { timers.set(++timerId, {callback, delay}); return timerId; },
        clearTimeout(id) { timers.delete(id); },
    });
    $('#scopeMode').value = 'selected';
    $('#maxRounds').value = '3';
    $('#filter').value = 'all';
    vm.runInContext(start + '\n' + controller, context);
    return {$, context, requests, timers, tabs, url: () => currentURL, historyRequests: () => historyRequests,
        pop(next) { currentURL = new URL(next); history.state = null; listeners.popstate(); }};
}

test('submits selected attributes, then keeps the report route through loading errors', async () => {
    const f = fixture();
    f.context.selected = {name:'自习室预约.zip', async arrayBuffer() { return new Uint8Array([80, 75]).buffer; }};
    const submitted = f.context.start();
    await flush();
    assert.equal(f.requests[0].route, 'projects');
    assert.equal(f.requests[0].data.filename, '自习室预约.zip');
    f.requests[0].resolve({version_id: 'project'});
    await flush();
    assert.equal(JSON.stringify(f.requests[1].data.requested_attributes), '["testability","security"]');
    assert.equal(f.requests[1].data.mode, 'pa');
    assert.equal(f.requests[1].data.max_rounds, 3);
    f.requests[1].resolve({review_id: firstId});
    await submitted;
    assert.equal(f.$('#submissionScreen').hidden, true);
    assert.equal(f.$('#reportLoading').hidden, false);

    f.context.openReview(secondId);
    assert.equal(f.requests[2].signal.aborted, true);
    f.requests[2].reject(Error('stale request'));
    f.requests[3].reject(Error('offline'));
    await flush();
    assert.equal(f.$('#submissionScreen').hidden, true);
    assert.equal(f.$('#reportError').hidden, false);
    assert.match(f.$('#reportErrorText').textContent, /offline/);

    const retry = f.$('#retryReport').onclick();
    f.requests[4].resolve({id: secondId, status: 'WAITING_INPUT', version_id: 'project', workflow: {
        revision: 9, scan: {status: 'DONE'}, advice: {status: 'PENDING'},
        attributes: {testability: {status: 'ERROR', phase: 'PLAN', error: {message: '需要配置模型'}}},
    }});
    await retry;
    assert.equal(f.$('#reportError').hidden, true);
    assert.equal(f.$('#reportSurface').hidden, false);
    assert.match(f.$('#workflowJobs').innerHTML, /重试当前步骤/);
    assert.equal(f.timers.size, 0);

    f.context.showTab('findings');
    assert.equal(f.url().searchParams.get('view'), 'findings');
    assert.equal(f.tabs.find(tab => tab.dataset.tab === 'findings').getAttribute('aria-current'), 'page');
    f.context.showTab('advice');
    f.$('#reportBack').onclick();
    assert.equal(f.url().searchParams.get('view'), null);
    const action = f.$('#workflowJobs').click({target: {closest: () => ({dataset: {
        action: 'retry', target: 'testability',
    }})}});
    assert.equal(f.requests[5].data.revision, 9);
    f.requests[5].resolve({review_id: secondId});
    await flush();
    f.requests[6].resolve({id: secondId, status: 'PLANNING'});
    await action;
    assert.ok([...f.timers.values()].some(timer => timer.delay === 1800));
    f.context.leaveReport();
    assert.equal(f.timers.size, 0);
    assert.equal(f.$('#submissionScreen').hidden, false);
});

test('opens a detail URL directly and stops polling completed offline reports', async () => {
    const f = fixture(home + '?review=' + firstId + '&view=architecture');
    assert.equal(f.$('#cover').hidden, true);
    f.requests[0].resolve({id: firstId, status: 'PARTIAL', mode: 'tools_only', findings: [{id: 'F1'}]});
    await flush();
    assert.equal(f.$('#architecture').classList.has('active'), true);
    assert.equal(f.$('#status').textContent, '本地扫描完成');
    assert.equal(f.$('#designRetry').hidden, true);
    assert.equal(f.timers.size, 0);
    f.pop(home + '?view=history');
    assert.equal(f.historyRequests(), 1);
});

test('puts the interaction log first and keeps the old activity link', async () => {
    const f = fixture(home + '?review=' + firstId + '&view=activity');
    assert.deepEqual(f.tabs.map(tab => tab.dataset.tab),
        ['activity', 'overview', 'findings', 'advice', 'architecture', 'raw']);
    assert.match(html, /id="activity"><section class="panel" id="reviewWorkflow"[\s\S]*?<\/section><div class="panel"><h2>执行记录与模型用量/);
    f.requests[0].resolve({id:firstId,status:'COMPLETED'});
    await flush();
    assert.equal(f.$('#activity').classList.has('active'), true);
    assert.equal(f.$('#pageTitle').textContent, '交互日志');
    f.context.showTab('overview');
    assert.equal(f.$('#activity').classList.has('active'), false);
    assert.equal(f.$('#pageTitle').textContent, '审查总览');
});

test('groups advice by attribute and preserves unattributed historical details', () => {
    const attr = {modifiability:'可修改性',testability:'可测试性',availability:'可用性'};
    const start = html.indexOf('const adviceFields=');
    const source = html.slice(start, html.indexOf('function adviceCard(', start));
    const groupAdvice = vm.runInNewContext(source + '\ngroupAdvice', {ATTR:attr});
    const attrIds = Object.keys(attr);
    const findings = new Map(attrIds.map((attribute,index)=>['F'+index,{finding:{attribute},number:index+1}]));
    const tactics = new Map(['MOD','TEST','AVL'].map((id,index)=>[id,{attribute:attrIds[index]}]));
    const old = {finding_ids:['F0','F1','F2'],tactic_ids:['MOD','TEST','AVL'],
        steps:['原合并步骤'],tradeoffs:['MOD：规则迁移','TEST：测试替身','AVL：失败处理']};
    const additions = [{finding_ids:['F0'],tactic_ids:['MOD'],steps:['规则集中'],verification:['复查变更范围']},
        {finding_ids:['F0'],tactic_ids:['MOD'],steps:['删除重复定义']}];
    const rows = JSON.parse(JSON.stringify(groupAdvice([old,...additions],findings,tactics)));
    assert.deepEqual(rows.entries.map(({attribute,refs,rec})=>
        [attribute,refs.map(ref=>ref.number),rec.tactic_ids,rec.tradeoffs]),[
        ['modifiability',[1],['MOD'],['MOD：规则迁移']],
        ['testability',[2],['TEST'],['TEST：测试替身']],
        ['availability',[3],['AVL'],['AVL：失败处理']],
    ]);
    assert.deepEqual(rows.entries[0].rec.steps, ['规则集中','删除重复定义']);
    assert.deepEqual(rows.entries[0].rec.verification, ['复查变更范围']);
    assert.deepEqual(rows.archived, [{steps:['原合并步骤']}]);
});

test('appends automatic handoffs in order and leaves branching decisions to Q', async () => {
    const f = fixture(home + '?review=' + firstId);
    const lines = [
        {speaker: 'Q', recipient: 'P', kind: 'dispatch', time: 1796120000, text: '请安排取证'},
        {speaker: 'P', kind: 'work', text: '正在定位源码'},
        {speaker: 'P', recipient: 'Q', text: '取证计划已交回'},
        {speaker: 'Q', recipient: 'A-TEST', kind: 'decision', text: '请开始评估'},
    ];
    const report = {id: firstId, status: 'DETECTING', workflow: {
        version: 2, max_rounds: 2, revision: 0, scan: {status: 'DONE'}, advice: {status: 'PENDING'},
        attributes: {testability: {agent: 'A-TEST', status: 'QUEUED', round: 2}},
        messages: lines.slice(0, 2),
    }};
    f.requests[0].resolve(report);
    await flush();
    const log = f.$('#workflowMessages');
    assert.equal(f.$('#workflowConversation').hidden, false);
    assert.equal(f.$('#workflowConversation').dataset.state, 'live');
    assert.match(log.innerHTML, /请安排取证.*正在定位源码/s);
    assert.match(log.innerHTML, /data-kind="dispatch".*data-role="Q".*→.*data-role="P".*datetime=/s);
    const refresh = f.context.poll();
    f.requests[1].resolve({...report, workflow: {...report.workflow, messages: lines}});
    await refresh;
    assert.match(log.innerHTML, /请安排取证.*正在定位源码.*取证计划已交回.*请开始评估/s);
    assert.match(log.innerHTML, /data-kind="report".*取证计划已交回.*data-kind="decision".*data-role="A-TEST"/s);
    assert.equal(log.innerHTML.match(/请安排取证/g).length, 1);
    assert.doesNotMatch(f.$('#workflowJobs').innerHTML, /data-action=/);
    const resume = f.context.poll();
    f.requests[2].resolve({...report, status: 'WAITING_INPUT', workflow: {...report.workflow,
        messages: lines, pause: {target: 'testability', code: 'timeout'},
        attributes: {testability: {agent: 'A-TEST', phase: 'ASSESS', status: 'ERROR', round: 2}},
    }});
    await resume;
    assert.equal(f.$('#workflowConversationState').textContent, '已暂停');
    assert.match(f.$('#workflowJobs').innerHTML, /恢复执行/);
    assert.doesNotMatch(f.$('#workflowJobs').innerHTML, /data-action="replan"|data-action="accept_incomplete"/);
});

test('follows the latest four messages and keeps earlier messages available', () => {
    const f = fixture();
    const messages = Array.from({length: 12}, (_, index) => ({speaker: 'Q', text: '消息 ' + index}));
    const show = (count, id = firstId) => {
        f.context.current = {id, status: 'DETECTING', workflow: {messages: messages.slice(0, count)}};
        f.context.renderCollaboration(f.context.current);
    };
    const log = f.$('#workflowMessages');
    const shown = () => [...log.innerHTML.matchAll(/<p>消息 (\d+)<\/p>/g)].map(match => Number(match[1]));
    const toggle = f.$('#workflowHistoryToggle');
    log.scrollHeight = 300;

    show(6);
    assert.deepEqual(shown(), [2, 3, 4, 5]);
    assert.equal(log.scrollTop, 300);
    assert.equal(f.$('#workflowMessageSummary').textContent, '最近 4 条 · 共 6 条');
    log.scrollTop = 10;
    show(7);
    assert.deepEqual(shown(), [3, 4, 5, 6]);
    assert.equal(log.scrollTop, 300);
    show(12);
    assert.deepEqual(shown(), [8, 9, 10, 11]);

    toggle.click();
    assert.deepEqual(shown(), messages.map((message, index) => index));
    assert.equal(toggle.textContent, '回到最新');
    assert.equal(log.scrollTop, 0);
    log.scrollTop = 20;
    messages.push({speaker: 'P', text: '消息 12'});
    show(13);
    assert.equal(shown().at(-1), 12);
    assert.equal(log.scrollTop, 20);
    toggle.click();
    assert.deepEqual(shown(), [9, 10, 11, 12]);
    assert.equal(log.scrollTop, 300);

    toggle.click();
    show(2, secondId);
    assert.deepEqual(shown(), [0, 1]);
    assert.equal(f.$('#workflowMessageFooter').hidden, true);
});

test('scope tabs keep Q and P messages with their own assessor', () => {
    const f = fixture();
    const scopes = f.$('#workflowMessageScopes');
    const log = f.$('#workflowMessages');
    const report = {id: firstId, status: 'DETECTING', workflow: {
        version: 2, attributes: {availability: {status: 'RUNNING'}, usability: {status: 'QUEUED'}},
        messages: [
            {speaker: 'Q', recipient: 'P', attribute: 'availability', text: '可用取证'},
            {speaker: 'P', recipient: 'Q', attribute: 'usability', text: '易用取证'},
            {speaker: 'A-AVL', recipient: 'Q', text: '历史可用回报'},
            {speaker: 'B', recipient: 'Q', text: '全局建议'},
        ],
    }};
    const switchTo = scope => scopes.click({target: {closest: () => ({dataset: {messageScope: scope}})}});
    f.context.current = report;
    f.context.renderCollaboration(report);
    assert.equal((scopes.innerHTML.match(/data-message-scope=/g) || []).length, 7);
    assert.match(scopes.innerHTML, /data-message-scope="availability"[^>]*>A-AVL<span data-state="live">执行中/);
    assert.match(scopes.innerHTML, /data-message-scope="usability"[^>]*>A-USE<span data-state="waiting">等待中/);
    assert.match(log.innerHTML, /全局建议/);

    switchTo('availability');
    assert.match(scopes.innerHTML, /data-message-scope="availability" aria-pressed="true"/);
    assert.match(log.innerHTML, /可用取证.*历史可用回报/s);
    assert.doesNotMatch(log.innerHTML, /易用取证|全局建议/);
    report.workflow.messages.push({speaker: 'P', recipient: 'Q', attribute: 'availability', text: '可用证据回报'});
    f.context.renderCollaboration(report);
    assert.match(log.innerHTML, /历史可用回报.*可用证据回报/s);

    switchTo('usability');
    assert.match(log.innerHTML, /易用取证/);
    assert.doesNotMatch(log.innerHTML, /可用取证|可用证据回报/);
    switchTo('security');
    assert.equal(log.hidden, true);
    assert.equal(f.$('#workflowMessageEmpty').textContent, '本轮未选择此指标');
});

test('dependency paths end at module borders and use straight orthogonal segments', () => {
    const graph = {nodes: Array.from({length: 8}, (_, id) => ({id})), edges: [
        {from: 0, to: 1}, {from: 1, to: 0}, {from: 0, to: 2}, {from: 0, to: 4},
        {from: 2, to: 7}, {from: 7, to: 1}, {from: 4, to: 4},
    ]};
    const source = html.slice(html.indexOf('function dependencyPoints('), html.indexOf('function renderDesign('));
    const svg = vm.runInNewContext(source + '\ngraphSVG(graph)', {graph, escape: String});
    const routes = [...svg.matchAll(/class="dependency-edge" d="M ([^"]+)"/g)];
    assert.equal(routes.length, graph.edges.length);
    const touchesBorder = (id, [x, y]) => {
        const left = 35 + (id % 3) * 270, top = 35 + Math.floor(id / 3) * 116;
        const onSide = (x === left || x === left + 220) && y >= top && y <= top + 62;
        const onEnd = (y === top || y === top + 62) && x >= left && x <= left + 220;
        return onSide || onEnd;
    };
    routes.forEach((route, i) => {
        const points = route[1].split(' L ').map(point => point.split(' ').map(Number));
        assert.ok(touchesBorder(graph.edges[i].from, points[0]));
        assert.ok(touchesBorder(graph.edges[i].to, points.at(-1)));
        points.slice(1).forEach(([x, y], j) => assert.ok(x === points[j][0] || y === points[j][1]));
    });
});
