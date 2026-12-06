const workflowLabels = {
    QUEUED: '等待执行', RUNNING: '执行中', PENDING: '等待指标结果', DONE: '已完成',
    EVIDENCE_INSUFFICIENT: '证据不足', NO_FINDINGS: '所查场景未发现风险',
    FINDINGS: '发现风险', NOT_APPLICABLE: '所查场景不适用', ERROR: '执行异常',
    ACCEPTED_INCOMPLETE: '部分完成', INCOMPLETE: '部分完成', SKIPPED: '已跳过', CANCELLED: '已取消',
    SCAN_ONLY: '结构扫描完成',
};
const workflowPhases = {SCAN: '项目扫描', PLAN: 'P 取证规划', CLI: '旧版运行步骤',
    ASSESS: '指标评估', DECIDE: 'Q 判断下一步', ADVICE: 'B 战术建议'};
const messageKinds = {dispatch: '分派', work: '执行', report: '回报', decision: '决策', error: '异常', status: '状态'};
const messageClock = new Intl.DateTimeFormat('zh-CN', {
    hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
});
const recentMessageLimit = 4;
const assessorNames = {modifiability: 'A-MOD', testability: 'A-TEST', availability: 'A-AVL',
    performance: 'A-PERF', security: 'A-SEC', usability: 'A-USE'};
let workflowView = '';
const workflowPending = new Set();
let messageReportId = null;
let messageCount = 0;
let showingMessageHistory = false;
let messageScope = 'all';
let renderedMessageScope = 'all';
let messageScopesMarkup = '';

function renderMessageScopes(report) {
    const scopes = $('#workflowMessageScopes');
    const scopeButton = (scope, label, hint, status, statusText) => '<button type="button" data-message-scope="' +
        scope + '" aria-pressed="' + (scope === messageScope) + '" aria-controls="workflowMessages" aria-label="' +
        escape([label, hint, statusText].filter(Boolean).join(' ')) + '" title="' + escape(hint) + '">' +
        escape(label) + (statusText ? '<span data-state="' + status + '">' +
        escape(statusText) + '</span>' : '') + '</button>';
    const markup = scopeButton('all', '全部', '全部角色交接', '', '') + Object.entries(assessorNames).map(([attr, agent]) => {
        const job = report?.workflow?.attributes?.[attr];
        const status = job?.status;
        if (status === 'RUNNING') return scopeButton(attr, agent, ATTR[attr], 'live', '执行中');
        if (status === 'QUEUED' || status === 'PENDING') return scopeButton(attr, agent, ATTR[attr], 'waiting', '等待中');
        if (status === 'ERROR') return scopeButton(attr, agent, ATTR[attr], 'paused', '已暂停');
        return scopeButton(attr, agent, ATTR[attr], 'idle', job ? '' : '未选');
    }).join('');
    if (markup === messageScopesMarkup) return;
    const focused = document.activeElement?.dataset?.messageScope;
    messageScopesMarkup = markup;
    scopes.innerHTML = markup;
    if (focused) scopes.querySelector('[data-message-scope="' + focused + '"]')?.focus({preventScroll: true});
}

function renderCollaboration(report, showHistory = showingMessageHistory) {
    const conversation = $('#workflowConversation');
    const list = $('#workflowMessages');
    const work = report?.workflow;
    const changedReport = report?.id !== messageReportId;
    if (changedReport) messageScope = 'all';
    const allMessages = work?.messages || [];
    const agent = work?.attributes?.[messageScope]?.agent || assessorNames[messageScope];
    const messages = messageScope === 'all' ? allMessages : allMessages.filter(message => message.attribute ?
        message.attribute === messageScope : message.speaker === agent || message.recipient === agent);
    conversation.hidden = !allMessages.length && (!(work?.version >= 2) || report.mode === 'tools_only');
    const state = activeStatuses.has(report?.status) || report?.design_status === 'DESIGNING' ? 'live' :
        report?.status === 'WAITING_INPUT' ? 'paused' : 'closed';
    conversation.dataset.state = state;
    $('#workflowConversationState').textContent = {live: '记录中', paused: '已暂停', closed: '已结束'}[state];
    renderMessageScopes(report);
    const emptyLog = $('#workflowMessageEmpty');
    emptyLog.hidden = messages.length > 0;
    emptyLog.textContent = messageScope !== 'all' && !work?.attributes?.[messageScope] ? '本轮未选择此指标' : '暂无交接记录';
    list.hidden = messages.length === 0;

    const resetReport = changedReport || renderedMessageScope !== messageScope || messageCount > messages.length;
    const hasHistory = messages.length > recentMessageLimit;
    showHistory = hasHistory && !resetReport && showHistory;
    const resetList = resetReport || showHistory !== showingMessageHistory;
    const first = showHistory ? 0 : Math.max(0, messages.length - recentMessageLimit);
    if (!resetList && messageCount === messages.length) return;

    $('#workflowMessageFooter').hidden = !hasHistory;
    $('#workflowMessageSummary').textContent = showHistory ? '共 ' + messages.length + ' 条' :
        '最近 ' + recentMessageLimit + ' 条 · 共 ' + messages.length + ' 条';
    $('#workflowHistoryToggle').textContent = showHistory ? '回到最新' : '查看历史';
    if (resetList) {
        list.setAttribute('aria-live', showHistory ? 'off' : 'polite');
        list.replaceChildren();
    }
    const added = messages.slice(resetList ? first : Math.max(first, messageCount)).map(message => {
        let kind = message.kind;
        if (!Object.hasOwn(messageKinds, kind)) {
            if (message.recipient) kind = message.recipient === 'Q' ? 'report' : 'dispatch';
            else kind = message.speaker === 'Q' ? 'status' : 'work';
        }
        const speaker = message.speaker || '';
        const actor = role => '<span class="message-actor" data-role="' + escape(role) + '">' + escape(role) + '</span>';
        const route = message.recipient ? '<span class="message-arrow">→</span>' + actor(message.recipient) : '';
        const scope = message.attribute ? '<span class="message-scope">' + escape(ATTR[message.attribute] || message.attribute) +
            (message.round ? ' · 第 ' + escape(message.round) + ' 轮' : '') + '</span>' : '';
        const stamped = new Date(message.time * 1000);
        const time = Number.isFinite(stamped.getTime()) ?
            '<time datetime="' + stamped.toISOString() + '">' + messageClock.format(stamped) + '</time>' : '';
        return '<li class="message-entry" data-kind="' + kind + '"><span class="message-avatar" data-role="' +
            escape(speaker) + '" aria-hidden="true">' + escape(speaker.slice(0, 1)) + '</span>' +
            '<div class="message-bubble"><div class="message-meta">' + actor(speaker) + route +
            '<span class="message-kind">' + messageKinds[kind] + '</span>' + scope + time +
            '</div><p>' + escape(message.text) + '</p></div></li>';
    }).join('');
    if (!showHistory && !resetList) {
        const firstPreviouslyVisible = Math.max(0, messageCount - recentMessageLimit);
        for (let i = firstPreviouslyVisible; i < Math.min(first, messageCount); i++) {
            list.firstElementChild.remove();
        }
    }
    list.insertAdjacentHTML('beforeend', added);
    messageReportId = report?.id;
    renderedMessageScope = messageScope;
    messageCount = messages.length;
    showingMessageHistory = showHistory;
    if (!showHistory) followRecentMessages();
    else if (resetList) list.scrollTop = 0;
}

function followRecentMessages() {
    const list = $('#workflowMessages');
    list.scrollTop = list.scrollHeight;
}

$('#workflowHistoryToggle').addEventListener('click', () => renderCollaboration(current, !showingMessageHistory));
$('#workflowMessageScopes').addEventListener('click', event => {
    const scope = event.target.closest('button[data-message-scope]')?.dataset.messageScope;
    if (!scope || scope === messageScope) return;
    messageScope = scope;
    renderCollaboration(current);
});

function renderWorkflow(report) {
    const panel = $('#reviewWorkflow');
    const workflow = report?.workflow;
    panel.hidden = !workflow;
    renderCollaboration(report);
    if (!workflow) {
        workflowView = '';
        return;
    }
    const pending = workflowPending.has(report.id);
    const version = JSON.stringify([report.id, report.status, workflow, pending]);
    if (version === workflowView) return;
    workflowView = version;
    $('#workflowStatus').textContent = reviewStatus(report);
    const jobs = [['scan', '项目扫描', workflow.scan],
        ...Object.entries(workflow.attributes).map(([attr, job]) => [attr, ATTR[attr], job]),
        ['advice', '战术建议', workflow.advice]];
    const available = report.status === 'WAITING_INPUT' && !pending;
    const auto = workflow.version >= 2;
    $('#workflowJobs').innerHTML = jobs.map(([target, label, job]) => {
        const button = (action, text, style) => '<button class="' + style + '" type="button" data-action="' +
            action + '" data-target="' + target + '">' + text + '</button>';
        const controls = [];
        if (available && auto && workflow.pause?.target === target) {
            controls.push(button('retry', '恢复执行', 'primary'));
        } else if (available && !auto) {
            if (job.status === 'ERROR') controls.push(button('retry', '重试当前步骤', 'primary'));
            if (job.status === 'EVIDENCE_INSUFFICIENT') controls.push(button('replan', '请 P 补证并重评', 'primary'));
            if (target !== 'scan' && ['ERROR', 'EVIDENCE_INSUFFICIENT'].includes(job.status)) {
                controls.push(button('accept_incomplete', '保留未完成，继续', 'secondary'));
            }
        }
        const error = job.error ? '<p>' + escape(job.error.message) + '</p><p class="muted">' +
            escape(job.error.guidance) + '</p>' : '';
        const gaps = job.feedback?.gaps || [];
        const details = gaps.length ? '<details data-disclosure="workflow-' + target + '" ' +
            (available && job.status === 'EVIDENCE_INSUFFICIENT' ? 'open' : '') +
            '><summary>证据不足的场景（' + gaps.length + '）</summary><ul>' + gaps.map(gap =>
                '<li><b>' + escape(gap.question) + '</b><p>' + escape(gap.reasons.join('；')) + '</p>' +
                (gap.requested_files.length ? '<p class="muted">待查文件 ' + escape(gap.requested_files.join('、')) + '</p>' : '') +
                '</li>').join('') + '</ul></details>' : '';
        return '<article class="quality-check"><div class="checkrow"><div><b>' + escape(label) + '</b>' +
            (job.agent && job.status !== 'SCAN_ONLY' ? ' <span class="muted">' +
                escape(job.agent + ' · 第 ' + job.round + ' 轮' + (auto ? ' / 上限 ' + workflow.max_rounds : '')) + '</span>' : '') +
            '</div><span class="badge">' + escape(workflowLabels[job.status] || job.status) + '</span></div>' +
            (['RUNNING', 'ERROR'].includes(job.status) ? '<p class="muted">' + escape(workflowPhases[job.phase]) + '</p>' : '') +
            (job.note ? '<p class="muted">' + escape(job.note) + '</p>' : '') + error + details +
            (controls.length ? '<div class="toolbar">' + controls.join(' ') + '</div>' : '') + '</article>';
    }).join('');
}

$('#workflowJobs').addEventListener('click', async event => {
    const button = event.target.closest('button[data-action]');
    if (!button || !current?.workflow || workflowPending.has(current.id)) return;
    const id = current.id;
    const data = {target: button.dataset.target, action: button.dataset.action, revision: current.workflow.revision};
    workflowPending.add(id);
    renderWorkflow(current);
    try {
        await api('reviews/' + id + '/actions', data);
    } catch (error) {
        toast(error.message);
    } finally {
        if (reviewId === id) await poll();
        workflowPending.delete(id);
        if (reviewId === id) renderWorkflow(current);
    }
});

const renderWithReport = render;
let renderedDisclosuresFor = null;
render = function () {
    const position = $('#workspaceScroll').scrollTop;
    const disclosures = current?.id === renderedDisclosuresFor ?
        new Map($$('#reportSurface details').map(element => [disclosureKey(element), element.open])) : new Map();
    renderWithReport();
    for (const element of $$('#reportSurface details')) {
        const key = disclosureKey(element);
        if (disclosures.has(key)) element.open = disclosures.get(key);
    }
    renderedDisclosuresFor = current?.id;
    updateShell();
    renderWorkflow(current);
    $('#workspaceScroll').scrollTop = position;
};

const sections = {activity: '交互日志', overview: '审查总览', findings: '问题与证据',
    advice: '战术建议', architecture: '目标架构', raw: '调试数据'};
const terminalStatuses = new Set(['COMPLETED', 'PARTIAL', 'FAILED', 'CANCELLED']);
const activeStatuses = new Set(['UPLOADED', 'SCANNING', 'PLANNING', 'DETECTING', 'VALIDATING', 'ADVISING']);
const homeRoute = {page: 'workspace', id: null, section: 'overview'};
const scrollPositions = new Map();
let route = homeRoute;
let reportError = '';
let reportSnapshot = '';
let pollController = null;
let pollTimer = null;
let comparison = null;
let operation = null;

function readRoute() {
    const params = new URLSearchParams(location.search);
    const view = params.get('view');
    if (['history', 'settings'].includes(view)) return {...homeRoute, page: view};
    const id = params.get('review');
    return /^[a-f0-9]{32}$/.test(id || '') ?
        {...homeRoute, id, section: Object.hasOwn(sections, view) ? view : 'overview'} : homeRoute;
}

function routeKey(value) {
    return [value.page, value.id, value.section].join('/');
}

function navigate(next, {replace = false, overviewInHistory = false, backEntry = !replace,
    returnTo = {...route, returnTo: window.history.state?.returnTo || null}} = {}) {
    if (routeKey(next) === routeKey(route)) return;
    const url = new URL(location.href);
    url.searchParams.delete('view');
    url.searchParams.delete('review');
    if (next.id) url.searchParams.set('review', next.id);
    if (next.page !== 'workspace') url.searchParams.set('view', next.page);
    else if (next.section !== 'overview') url.searchParams.set('view', next.section);
    window.history[replace ? 'replaceState' : 'pushState']({returnTo, overviewInHistory, backEntry}, '', url);
    applyRoute(next);
}

function applyRoute(next) {
    const scroll = $('#workspaceScroll');
    scrollPositions.set(routeKey(route), scroll.scrollTop);
    const changedReport = reviewId !== next.id;
    route = next;
    reviewId = next.id;
    if (changedReport) {
        stopPolling();
        current = null;
        reportSnapshot = '';
        reportError = '';
        comparison = null;
        $('#recheckResult').hidden = true;
        $('#recheckResult').replaceChildren();
        $('#evidenceDialog').close();
        $$('[name=followAttribute]').forEach(input => { input.checked = false; });
        if ($('#filter').value !== 'all') {
            $('#filter').value = 'all';
            $('#filter').dispatchEvent(new Event('change'));
        }
    }
    $$('.view').forEach(element => element.classList.toggle('hidden', element.id !== route.page));
    closeSelectMenu();
    updateShell();
    if (current?.workflow && route.section === 'activity' && !showingMessageHistory) followRecentMessages();
    scroll.scrollTop = scrollPositions.get(routeKey(route)) || 0;
    if (changedReport && reviewId) void poll();
    if (route.page === 'history') void loadHistory();
    if (route.page === 'settings') void showSettings();
}

function openReview(id) {
    navigate({...homeRoute, id});
}

function showTab(section) {
    if (!reviewId || !Object.hasOwn(sections, section) || section === route.section) return;
    const state = window.history.state;
    if (section === 'overview' && state?.overviewInHistory) {
        window.history.back();
        return;
    }
    const fromOverview = route.section === 'overview';
    navigate({...route, section}, {replace: !fromOverview, returnTo: state?.returnTo || homeRoute,
        overviewInHistory: fromOverview || state?.overviewInHistory,
        backEntry: state?.backEntry || false});
}

function returnToPreviousPage() {
    const state = window.history.state;
    if (state?.backEntry) {
        window.history.back();
        return;
    }
    const target = state?.returnTo || homeRoute;
    navigate({page: target.page, id: target.id, section: target.section},
        {replace: true, returnTo: target.returnTo || homeRoute});
}

function leaveReport() {
    selected = null;
    $('#file').value = '';
    $('#fileLabel').textContent = '拖入 ZIP 文件，或点击选择';
    navigate(homeRoute);
    $('#file').focus({preventScroll: true});
}

function reviewStatus(report) {
    if (report?.mode === 'tools_only' && report.status === 'PARTIAL') return '本地扫描完成';
    if (report?.status === 'WAITING_INPUT' && report.workflow?.pause) return '任务已暂停';
    return STATUS[report?.status] || '等待扫描';
}

function updateShell() {
    const onReport = route.page === 'workspace' && !!reviewId;
    const detail = onReport && route.section !== 'overview';
    const ended = terminalStatuses.has(current?.status);
    const status = reviewStatus(current);
    $('#submissionScreen').hidden = onReport;
    $('#reportLoading').hidden = !onReport || !!current || !!reportError;
    $('#reportError').hidden = !onReport || !reportError;
    if (!$('#reportError').hidden) $('#reportErrorText').textContent = reportError;
    $('#reportSurface').hidden = !onReport || !current;
    $('#pageTitle').textContent = onReport ? sections[route.section] : '新建审查';
    $('#status').textContent = status;
    $('#cancel').hidden = !onReport || !current || ended;
    $('#cancel').disabled = operation === 'cancel';
    $('#export').hidden = !onReport || !current;
    $('#backNav').hidden = route.page === 'workspace';
    const back = $('#reportBack');
    const parent = window.history.state?.returnTo;
    back.hidden = !onReport;
    back.textContent = detail ? '返回审查总览' : parent?.page === 'history' ? '返回历史审查' :
        parent?.id ? '返回原报告' : '返回新建审查';
    $('#newReview').classList.toggle('active', route.page === 'workspace' && parent?.page !== 'history');
    $('[data-nav="history"]').classList.toggle('active', route.page === 'history' || (onReport && parent?.page === 'history'));
    $('#settingsNav').classList.toggle('active', route.page === 'settings');
    const crumb = $('#crumb');
    crumb.textContent = onReport ? (detail ? '审查总览 / ' + sections[route.section] : sections.overview) :
        ({workspace: '新建审查', history: '历史审查', settings: '模型与 API 设置'}[route.page]);
    document.body.classList.toggle('report-detail', !!detail);
    $$('#reportSurface .section').forEach(element => element.classList.toggle('active', element.id === route.section));
    $$('[data-tab]').forEach(button => {
        const active = button.dataset.tab === route.section;
        button.classList.toggle('active', active);
        if (active) button.setAttribute('aria-current', 'page');
        else button.removeAttribute('aria-current');
    });
    $('#followupReview').hidden = !ended || !current?.version_id;
    $('#continueSelected').disabled = operation === 'followup';
    $('#continueAll').disabled = operation === 'followup';
    $('#nextDesign').hidden = !current?.design_status || ['SKIPPED', 'CANCELLED'].includes(current.design_status) || !!detail;
    $('#architectureProgress').textContent = {DESIGNING: '正在生成方案…', READY: '方案已生成',
        NEEDS_REVISION: '方案待修订', FAILED: '生成失败，可重试'}[current?.design_status] || '';
    $('#designRetry').hidden = current?.design_status !== 'FAILED' || current?.status === 'CANCELLED';
    $('#designRetry').disabled = operation === 'design';
}

function disclosureKey(element) {
    return element.dataset.disclosure || element.id ||
        (element.closest('[id]')?.id || 'report') + ':' + element.querySelector('summary')?.textContent;
}

function stopPolling() {
    clearTimeout(pollTimer);
    pollTimer = null;
    pollController?.abort();
    pollController = null;
}

async function poll() {
    if (!reviewId || route.page !== 'workspace') return;
    stopPolling();
    const id = reviewId;
    const controller = new AbortController();
    pollController = controller;
    let timedOut = false;
    const deadline = setTimeout(() => { timedOut = true; controller.abort(); }, 12000);
    const stillCurrent = () => pollController === controller && reviewId === id;
    reportError = '';
    updateShell();
    try {
        const report = await api('reviews/' + id, undefined, controller.signal);
        if (!stillCurrent()) return;
        const snapshot = JSON.stringify(report);
        current = report;
        if (snapshot !== reportSnapshot) {
            render();
            reportSnapshot = snapshot;
        }
        if (activeStatuses.has(report.status) || report.design_status === 'DESIGNING') {
            pollTimer = setTimeout(poll, 1800);
        }
        if (['COMPLETED', 'PARTIAL'].includes(report.status)) void loadComparison(report);
    } catch (error) {
        if (!stillCurrent() || (error.name === 'AbortError' && !timedOut)) return;
        reportError = timedOut ? '加载报告超时，请重试。' : '无法加载报告。' + error.message;
        updateShell();
    } finally {
        clearTimeout(deadline);
        if (stillCurrent()) pollController = null;
    }
}

async function loadComparison(report, retry = false) {
    const id = report.id;
    const baseline = report.baseline_review_id;
    if (!baseline || (comparison?.id === id && !retry)) return;
    const request = {id};
    comparison = request;
    const box = $('#recheckResult');
    box.hidden = false;
    box.textContent = '正在加载复查对比…';
    try {
        const result = await api('reviews/' + baseline + '/compare', {other_review_id: id});
        if (comparison !== request || reviewId !== id) return;
        box.innerHTML = '<h3>复查对比</h3><p class="muted">' + escape(result.note) + '</p>' +
            [['disappeared_candidates', '本次未再发现'], ['retained', '本次仍有发现'], ['new_candidates', '本次新增']]
                .map(([key, label]) => '<h4>' + label + '</h4>' + list(result[key])).join('');
    } catch (error) {
        if (comparison !== request || reviewId !== id) return;
        box.textContent = '无法加载复查对比。' + error.message;
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = '重新加载';
        button.onclick = () => loadComparison(report, true);
        box.append(button);
    }
}

async function withReportOperation(name, action) {
    if (!current || operation) return;
    const id = reviewId;
    operation = name;
    updateShell();
    try {
        await action(id);
    } catch (error) {
        toast(error.message);
    } finally {
        operation = null;
        updateShell();
    }
}

function continueReview(all) {
    if (!terminalStatuses.has(current?.status)) return;
    const attrs = $$('[name=followAttribute]:checked').map(input => input.value);
    if (!all && !attrs.length) return toast('请至少选择一个质量属性');
    return withReportOperation('followup', async id => {
        const report = current;
        const result = await api('reviews', {version_id: report.version_id,
            mode: report.mode === 'a_only' ? 'pa' : report.mode, scope_mode: all ? 'all' : 'selected',
            requested_attributes: all ? [] : attrs, max_rounds: report.workflow?.max_rounds || 2});
        if (reviewId === id) openReview(result.review_id);
    });
}

function enterWorkspace() {
    $('#cover').hidden = true;
    document.body.classList.remove('welcome-open');
    $('.shell').inert = false;
    try { sessionStorage.setItem('archreview-entered', '1'); } catch {}
}

$('#enterApp').onclick = enterWorkspace;
$('#newReview').onclick = leaveReport;
$('#homeNav').onclick = leaveReport;
$('[data-nav="history"]').onclick = () => navigate({...homeRoute, page: 'history'});
$('#settingsNav').onclick = () => navigate({...homeRoute, page: 'settings'});
$('#backNav').onclick = returnToPreviousPage;
$('#reportBack').onclick = () => route.section === 'overview' ? returnToPreviousPage() : showTab('overview');
$('#retryReport').onclick = poll;
$$('[data-tab]').forEach(button => { button.onclick = () => showTab(button.dataset.tab); });
$('#goArchitecture').onclick = () => showTab('architecture');
$('#backReview').onclick = () => showTab('findings');
$('#filter').onchange = () => { if (current) render(); };
$('#continueSelected').onclick = () => continueReview(false);
$('#continueAll').onclick = () => continueReview(true);
$('#cancel').onclick = () => withReportOperation('cancel', async id => {
    await api('reviews/' + id + '/cancel', {});
    if (reviewId === id) await poll();
});
$('#designRetry').onclick = () => withReportOperation('design', async id => {
    await api('reviews/' + id + '/proposals', {});
    if (reviewId === id) await poll();
});
$('#export').onclick = () => {
    if (!current) return;
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([JSON.stringify(current, null, 2)], {type: 'application/json'}));
    link.download = '架构审查-' + reviewId.slice(0, 8) + '.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};

window.addEventListener('popstate', () => applyRoute(readRoute()));
const initialRoute = readRoute();
let entered = false;
try { entered = sessionStorage.getItem('archreview-entered') === '1'; } catch {}
if (entered || routeKey(initialRoute) !== routeKey(homeRoute)) enterWorkspace();
applyRoute(initialRoute);
