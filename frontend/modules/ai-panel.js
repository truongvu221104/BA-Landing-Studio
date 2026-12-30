globalThis.StudioAI = (() => {
  const { defaults, validURL, templates, input, prompt, validate } = AICore
  const key = 'ba.ai.v1'
  function read() {
    const value = JSON.parse(localStorage[key] || 'null')
    return {
      history: [],
      notes: {},
      ...value,
      config: { ...defaults, ...value?.config },
    }
  }
  const statuses = {
    'Awaiting Confirmation': 'Chờ xác nhận',
    'Awaiting Response': 'Chờ phản hồi',
    'Awaiting Review': 'Chờ BA duyệt',
    Completed: 'Hoàn tất',
    Cancelled: 'Đã hủy',
    Timeout: 'Quá hạn',
    Stale: 'Dữ liệu đã đổi',
  }
  const summarize = (r) => [templates[r.tab].name, statusLabel(r)].join(' · ')
  const statusLabel = (r) =>
    r.copied && !r.sent && r.status === 'Awaiting Confirmation'
      ? 'Đã sao chép'
      : statuses[r.status] || r.status
  const panel = document.createElement('dialog')
  panel.id = 'aiPanel'

  panel.setAttribute('aria-label', 'Trợ lý AI')
  document.body.append(panel)
  const $ = (id) => document.getElementById('ai-' + id)
  const header = () => {
    $('status').textContent = 'Trợ lý AI'
    $('status').title = paid()
      ? 'API có thể tính phí'
      : read().active
        ? 'Tiếp tục yêu cầu'
        : 'Mở trợ lý AI'
  }
  let opener, pending
  const compact = matchMedia('(max-width:1279px)')
  compact.onchange = () => {
    if (!panel.open || !panel.classList.contains('drawer')) return
    const focus = document.activeElement
    panel.close()
    compact.matches ? panel.showModal() : panel.show()
    if (panel.contains(focus)) focus.focus({ preventScroll: true })
  }
  const drafts = new Map()
  const answers = new Map()
  function rememberPicks() {
    const draft = drafts.get(current)
    if ($('review') && review && draft?.review === review)
      draft.picks = Array.from(
        panel.querySelectorAll('[id^=ai-pick]:checked'),
        (e) => e.id,
      )
  }
  function closePanel() {
    pending = null
    rememberPicks()
    panel.close()
    panel.replaceChildren()
    if (opener?.isConnected) opener.focus({ preventScroll: true })
    else $('status').focus({ preventScroll: true })
  }
  panel.oncancel = (e) => {
    e.preventDefault()
    closePanel()
  }
  document.addEventListener('keydown', (e) => {
    if (
      e.key === 'Escape' &&
      panel.open &&
      !document.querySelector('dialog:modal') &&
      !e.defaultPrevented
    )
      closePanel()
  })
  function paid() {
    const c = read().config
    return c.api === true && c.provider === 'api'
  }
  const button = (op, label, on = false) =>
    '<button ' +
    (on ? 'class="on"' : '') +
    ' data-action="' +
    op +
    '">' +
    label +
    '</button>'
  const pretty = (x) => '<pre>' + esc(JSON.stringify(x, null, 2)) + '</pre>'
  const hash = async (text) =>
    Array.from(
      new Uint8Array(
        await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)),
      ),
      (n) => n.toString(16).padStart(2, '0'),
    ).join('')
  let current, review, savedNotes
  // Only the current tab holds prompts and raw responses. Persist metadata and accepted notes.
  function pruneDrafts(s) {
    const ids = new Set(
      [s.active, ...s.history].filter(Boolean).map((x) => x.ids.requestId),
    )
    for (const id of drafts.keys()) if (!ids.has(id)) drafts.delete(id)
  }
  function saveState(s) {
    localStorage[key] = JSON.stringify(s)
    pruneDrafts(s)
    header()
  }
  function finish(s, status) {
    const r = s.active
    s.history.unshift({
      ...r,
      status,
      ended: Date.now(),
      url: undefined,
      storage: undefined,
    })
    s.history.length = Math.min(80, s.history.length)
    delete s.active
    saveState(s)
  }

  const fold = (name, content) =>
    `<details><summary>${name}</summary>${content}</details>`
  const row = (k, v) => `<dt>${k}</dt><dd>${esc(String(v))}</dd>`
  const link = (url, label = 'Mở ChatGPT') =>
    `<a href="${esc(validURL(url) ? url : 'https://chatgpt.com/')}" target="_blank" rel="noopener noreferrer">${label} ↗</a>`
  function view(html, footer = '', section = 'work', title = '') {
    rememberPicks()
    const modal = !!title || compact.matches
    if (!panel.open) opener = document.activeElement
    if (panel.open && modal !== panel.matches(':modal')) panel.close()
    panel.setAttribute('aria-label', title || 'Trợ lý AI')
    panel.className = title ? 'setup' : 'drawer'
    const icon = (op, label, glyph) =>
      `<button class="icon" title="${label}" aria-label="${label}" data-action="${op}">${glyph}</button>`
    panel.innerHTML = `<div class="ai-bar">${
      title
        ? '<span class="mark" aria-hidden="true">✦</span><strong>' +
          title +
          '</strong>'
        : button('home', 'Trợ lý AI', section === 'work') +
          button('history', 'Lịch sử', section === 'history') +
          icon('settings', 'Cài đặt', '⚙')
    }
    ${icon('close', 'Đóng', '×')}</div>
    <div role="alert" id="ai-error"></div><div class="content">${html}</div>${footer ? '<div class="actions">' + footer + '</div>' : ''}`
    for (const selected of panel.querySelectorAll('.ai-bar .on,.tabs .on'))
      selected.setAttribute('aria-current', 'page')
    for (const field of panel.querySelectorAll('[id^=ai-answer]'))
      field.value = answers.get(panel.dataset.notes + field.id) || ''
    if (!panel.open) modal ? panel.showModal() : panel.show()
    panel.querySelector('.ai-bar button').focus({ preventScroll: true })
  }
  function settings(c, edit = false) {
    const saved = validURL(c.url) || paid()
    if (edit)
      c = {
        ...c,
        model: defaults.model,
        project: defaults.project,
        mode: defaults.mode,
      }
    const facts = `<dl>${row('Project', c.project)}${row('Model yêu cầu', c.model)}${row('Chế độ', c.mode)}
    ${row('API tính phí', paid() ? 'Đã cho phép' : 'Không sử dụng')}`
    if (saved && !edit)
      return view(
        `<p class="state">Đã lưu thiết lập ChatGPT</p>${facts}
    ${row('Phương thức', paid() ? 'API riêng và ChatGPT thủ công' : 'Thủ công')}
    ${row('Xác minh', 'Chưa xác minh model')}</dl>
    ${validURL(c.url) ? link(c.url, 'Mở cuộc hội thoại') : ''}
    <p>Vui lòng kiểm tra mô hình và chế độ trực tiếp trên ChatGPT.</p>`,
        button('disconnect', 'Ngắt kết nối') +
          button('edit', 'Chỉnh sửa thiết lập', true),
        '',
        'ChatGPT',
      )
    view(
      `<p class="state">${saved ? 'Chỉnh sửa thiết lập' : 'Chưa thiết lập'}</p>
    <strong>1. Mở cuộc hội thoại ChatGPT</strong>
    <p>Trong Project ${esc(c.project)}, mở cuộc hội thoại cần dùng và sao chép đường dẫn trên thanh địa chỉ.</p>
    ${link(c.url)}
    <label for="ai-url">2. Đường dẫn cuộc hội thoại ChatGPT</label>
    <input id="ai-url" type="url" required autocomplete="off" placeholder="https://chatgpt.com/c/…" aria-describedby="ai-hint" value="${esc(c.url)}">
    <small id="ai-hint" aria-live="polite"></small>
    ${facts}</dl>
    <details><summary>Cài đặt nâng cao</summary>
    <label>Phương thức kết nối<select id="ai-provider"><option value="manual">ChatGPT thủ công</option><option value="api" ${paid() ? 'selected' : ''}>Cho phép thêm OpenAI API</option></select></label>
    <div id="ai-billing"><p>API dùng mô hình riêng cho chức năng cũ. Trợ lý vẫn dùng ChatGPT thủ công.</p>
    <label><input type="checkbox" id="ai-api" ${paid() ? 'checked' : ''}> Cho phép OpenAI API tính phí</label>
    <label>Số lần thử lại API<input type="number" id="ai-retries" min="0" max="3" value="${Number(c.retries)}"></label></div>
    <label>Thời gian chờ (giây)<input type="number" id="ai-timeout" min="1" max="86400" value="${Number(c.timeout)}"></label>
    <label><input id="ai-confirm" type="checkbox" ${c.confirm ? 'checked' : ''}> Xác nhận trước khi sao chép</label>
    <p>Luôn kiểm tra đúng mô hình. Chế độ thủ công không tự thử lại.</p>
    ${button('check', 'Kiểm tra kết nối')}${button('modelCheck', 'Kiểm tra model')}${button('test', 'Tạo yêu cầu kiểm thử')}${button('reset', 'Khôi phục mặc định')}</details>`,
      button(saved ? 'settings' : pending ? 'close' : 'back', 'Hủy') +
        button('save', 'Lưu thiết lập', true),
      '',
      'Kết nối ChatGPT',
    )
    function update() {
      const url = $('url').value.trim(),
        api = $('provider').value === 'api'
      $('billing').hidden = !api
      if (!api) $('api').checked = false
      const invalid = !validURL(url) && (!api || !!url)
      $('url').required = !api
      $('url').setAttribute('aria-invalid', String(invalid && !!url))
      $('hint').textContent =
        invalid && url
          ? 'Dán đường dẫn HTTPS riêng từ chatgpt.com/c/… hoặc /g/g-…/c/… Không dùng link chia sẻ hay tham số.'
          : 'Dán đường dẫn vào đây. Chỉ cần thiết lập một lần.'
      panel.querySelector('[data-action=save]').disabled =
        invalid || (api && !$('api').checked)
    }
    $('url').oninput = $('provider').onchange = $('api').onchange = update
    update()
    $('url').focus({ preventScroll: true })
  }
  function historyView(s) {
    const active = s.active
    const list = [active, ...s.history].filter(Boolean)
    const options = (values) =>
      [...new Set(values)].map((x) => `<option>${esc(x)}</option>`).join('')
    view(
      `${tabsAI(false)}<label>Tìm yêu cầu<input type="search" id="ai-query" placeholder="Tên yêu cầu hoặc dự án"></label>
    <select aria-label="Trạng thái" id="ai-filter"><option value="">Mọi trạng thái</option>${options(list.map((x) => statusLabel(x)))}</select>
    ${fold(
      'Lọc theo dự án, bước và ngày',
      `<select aria-label="Dự án" id="ai-projectFilter"><option value="">Mọi dự án</option>${options(list.map((x) => x.file || x.ids.projectId))}</select>
    <select aria-label="Bước" id="ai-step"><option value="">Mọi bước</option>${options(list.map((x) => templates[x.tab].name))}</select><label>Ngày tạo<input type="date" id="ai-date"></label>`,
    )}
    <div id="ai-list"></div>${fold('Quản lý dữ liệu', button('clear', 'Xóa lịch sử') + button('clearNotes', 'Xóa kho đề xuất'))}`,
      '',
      'history',
    )
    function filter() {
      $('list').innerHTML =
        list
          .filter((x) => {
            const file = x.file || x.ids.projectId
            return (
              (!$('filter').value || $('filter').value === statusLabel(x)) &&
              (!$('step').value || $('step').value === templates[x.tab].name) &&
              (!$('projectFilter').value ||
                $('projectFilter').value === file) &&
              (!$('date').value ||
                new Date(x.created).toDateString() ===
                  new Date($('date').value + 'T00:00').toDateString()) &&
              (summarize(x) + ' ' + file)
                .toLowerCase()
                .includes($('query').value.toLowerCase())
            )
          })
          .map((x) => {
            const { url, storage, ...meta } = x
            const {
              preview,
              response: raw,
              applied,
            } = drafts.get(x.ids.requestId) || {}
            return fold(
              `${esc(summarize(x))}<small>${esc(x.file || x.ids.projectId)} · ${new Date(x.created).toLocaleString('vi-VN')}</small>`,
              (x === active ? button('work', 'Tiếp tục') : '') +
                `<p>${esc(x.model)} · ${esc(x.mode)} · Chưa xác minh model${x.userCheckedTarget ? ' · Người dùng đã xác nhận' : ''}</p>
        <p>${esc(x.error || x.validation || 'Chưa kiểm tra')} · ${Math.round(((x.ended || Date.now()) - x.created) / 1000)} giây</p>` +
                (preview
                  ? fold(
                      'Prompt và dữ liệu đầu vào',
                      '<pre>' + esc(preview) + '</pre>',
                    )
                  : '') +
                (raw ? fold('Phản hồi', '<pre>' + esc(raw) + '</pre>') : '') +
                (applied
                  ? fold('Đã áp dụng', pretty(applied))
                  : x.appliedCount
                    ? '<p>Đã lưu ' + x.appliedCount + ' đề xuất</p>'
                    : '') +
                (!preview
                  ? '<small>Prompt và phản hồi gốc chỉ có trong phiên làm việc ban đầu.</small>'
                  : '') +
                fold('Chi tiết kỹ thuật', pretty(meta)),
            )
          })
          .join('') || '<p>Không tìm thấy yêu cầu.</p>'
    }
    for (const k of ['query', 'filter', 'projectFilter', 'step', 'date'])
      $(k).oninput = filter
    filter()
  }
  const tabsAI = (notes) =>
    `<div class="tabs">${button('history', 'Yêu cầu AI', !notes)}${button('notes', 'Đề xuất đã lưu', notes)}</div>`
  function requireURL(url) {
    if (!validURL(url))
      throw Error(
        'Hãy lưu URL dạng https://chatgpt.com/c/… hoặc https://chatgpt.com/g/g-…/c/…',
      )
  }
  async function snapshot(i) {
    const raw = i === -1 ? 'TEST' : JSON.stringify(d)
    const stored = i === -1 ? '' : localStorage.order || ''
    const [version, storage] = await Promise.all([hash(raw), hash(stored)])
    if (
      i !== -1 &&
      (raw !== JSON.stringify(d) || stored !== (localStorage.order || ''))
    )
      throw Error('Order vừa đổi. Thử lại.')
    return { version, storage, raw, stored }
  }
  function noteKey(r) {
    return r.ids.orderVersion + '-' + r.tab
  }
  function archive(notes, exclude) {
    return (
      Object.entries(notes)
        .filter(([k, n]) => k !== exclude && n.items.length)
        .map(([k, n]) =>
          fold(
            esc(n.items[0].file) +
              ' · ' +
              templates[k.split('-').pop()].name +
              ' · ' +
              n.items.length,
            n.items
              .map(({ item, source, answer }) =>
                fold(
                  esc(item.title),
                  '<p>' +
                    esc(item.detail) +
                    '</p><p>' +
                    esc(answer ? 'Đã khóa · ' + answer : 'Đã lưu') +
                    '</p>' +
                    fold('Nguồn', pretty(source)) +
                    fold('Chi tiết', pretty(item)),
                ),
              )
              .join(''),
          ),
        )
        .join('') || '<p>Chưa có đề xuất khác.</p>'
    )
  }
  function projectLabel() {
    return (
      [d.file?.match(/\bT\d{3,}\b/i)?.[0], d.meta?.['Tên']?.value]
        .filter(Boolean)
        .join(' · ') ||
      d.file ||
      'Order'
    )
  }
  async function dispatch(op) {
    const s = read(),
      c = s.config,
      r = s.active

    if (op === 'back') {
      pending = null
      return dispatch('home')
    }
    if (op === 'home') {
      if (r) return dispatch('work')
      if (!validURL(c.url) && !paid())
        return view(
          '<h2>Trợ lý AI</h2><p>Bạn chưa thiết lập ChatGPT.</p>',
          button('edit', 'Thiết lập ngay', true),
        )
      return view(
        '<h2>Trợ lý AI</h2><p class="state">Đã lưu thiết lập ChatGPT</p><p>' +
          esc(c.model) +
          ' · ' +
          esc(c.mode) +
          ' · Chưa xác minh model</p>' +
          (d && tab !== 7
            ? '<h3>' +
              templates[tab].name +
              '</h3><p>' +
              esc(projectLabel()) +
              '</p>'
            : '<p>Mở Order để bắt đầu phân tích.</p>'),
        d && tab !== 7 ? button('work', 'Phân tích thêm với AI', true) : '',
      )
    }
    if (op === 'settings' || op === 'edit') return settings(c, op === 'edit')
    if (op === 'close') return closePanel()
    if (op === 'modelCheck')
      throw Error(
        'Không thể xác minh tự động. Mở ChatGPT và chọn GPT-6.2 Sol, chế độ Instant.',
      )
    if (
      op === 'test' &&
      $('url') &&
      (!validURL(c.url) || $('url').value.trim() !== c.url)
    )
      throw Error('Lưu thiết lập trước khi thử.')
    if (op === 'paste' || op === 'erase') {
      const field = $('raw')
      const value = op === 'erase' ? '' : await navigator.clipboard.readText()
      if (value.length > 120000) throw Error('Phản hồi dài hơn 120.000 ký tự.')
      if (field.isConnected) {
        field.value = value
        field.dispatchEvent(new Event('input'))
        field.focus()
      }
      return
    }
    if (op === 'copyError')
      return navigator.clipboard.writeText($('error').textContent)
    if (op === 'all' || op === 'none') {
      for (const box of panel.querySelectorAll('[id^=ai-pick]:enabled'))
        box.checked = op === 'all'
      return
    }
    if (op === 'test' && r)
      throw Error('Đã có yêu cầu đang chờ. Mở Yêu cầu để xử lý hoặc hủy.')
    if (op === 'check') {
      requireURL($('url').value.trim())
      $('error').textContent = navigator.onLine
        ? 'Đường dẫn hợp lệ. Mở ChatGPT để kiểm tra đăng nhập và Project.'
        : 'Đang ngoại tuyến. Kiểm tra mạng.'
      return
    }
    if (['save', 'reset', 'disconnect'].includes(op)) {
      if (
        op === 'reset' &&
        !confirm('Khôi phục mặc định và bỏ thiết lập hiện tại?')
      )
        return
      if (
        op === 'disconnect' &&
        !r &&
        !confirm('Ngắt kết nối ChatGPT trên trình duyệt này?')
      )
        return
      if (r && op === 'disconnect') {
        if (!confirm('Hủy yêu cầu đang chờ và ngắt kết nối?')) return
        finish(s, 'Cancelled')
      }
      let next = { ...defaults }
      if (op === 'disconnect')
        next = { ...c, url: '', provider: 'manual', api: false }
      if (op === 'save') {
        for (const k in defaults) {
          const e = $(k)
          if (!e) continue
          next[k] =
            e.type === 'checkbox'
              ? e.checked
              : e.type === 'number'
                ? e.valueAsNumber
                : e.value.trim()
        }
        if (next.provider === 'manual') {
          next.api = false
          next.retries = 0
        }
        if (next.url || next.provider === 'manual') requireURL(next.url)
        if (
          !next.model ||
          !next.project ||
          !Number.isInteger(next.timeout) ||
          next.timeout < 1 ||
          next.timeout > 86400 ||
          !Number.isInteger(next.retries) ||
          next.retries < 0 ||
          next.retries > 3
        )
          throw Error(
            'Nhập Project, model, thời gian 1–86400 giây và 0–3 lần thử lại API.',
          )
        if (next.provider === 'api' && !next.api)
          throw Error('API cần cho phép tính phí riêng.')
      }
      if (
        r &&
        op === 'save' &&
        Object.keys(defaults).every((k) => c[k] === next[k])
      )
        return settings(c)
      if (r && op !== 'disconnect') {
        if (
          !confirm(
            'Đổi thiết lập sẽ đóng yêu cầu hiện tại và lưu vào lịch sử. Tiếp tục?',
          )
        )
          return
        finish(s, 'Cancelled')
      }
      s.config = next
      saveState(s)

      if (op === 'save' && pending && next.url) {
        const ctx = pending
        pending = null
        if (tab === ctx.tab && d === ctx.order) return dispatch('work')
      }
      settings(next)
      return
    }
    if (op === 'clear') {
      if (!confirm('Xóa lịch sử yêu cầu đã đóng?')) return
      s.history = []
      saveState(s)
      op = 'history'
    }
    if (
      op === 'clearNotes' &&
      confirm('Xóa tất cả đề xuất AI cục bộ, gồm câu trả lời và bản hoàn tác?')
    ) {
      answers.clear()
      s.notes = {}
      saveState(s)
    }
    if (op === 'clearNotes') op = 'history'
    if (op === 'history') return historyView(s)
    if (
      op === 'notes' ||
      op === 'undo' ||
      op.startsWith('lock-') ||
      op.startsWith('remove-')
    ) {
      if (!d || tab === 7)
        return view(
          tabsAI(true) +
            '<p>Mở đúng phiên bản Order để chỉnh sửa đề xuất.</p>' +
            archive(s.notes),
          '',
          'history',
        )
      const step = tab
      const id = (await snapshot(step)).version + '-' + step
      if (step !== tab) throw Error('Bước vừa đổi. Mở lại đề xuất.')
      const n = s.notes[id]
      if (
        op !== 'notes' &&
        (panel.dataset.notes !== id || savedNotes !== JSON.stringify(n))
      )
        throw Error('Bước hoặc Order đã đổi. Mở lại đề xuất.')
      panel.dataset.notes = id
      if (op.startsWith('remove-') && n) {
        const j = Number(op.slice(7))
        if (!n.items[j] || n.items[j].answer)
          throw Error('Đề xuất đã khóa hoặc không còn tồn tại.')
        if (!confirm('Xóa đề xuất này khỏi phiên bản hiện tại?')) return
        n.previous = structuredClone(n.items)
        n.items.splice(j, 1)
        answers.clear()
        saveState(s)
      }
      if (op === 'undo' && n) {
        if (n.previous?.length) n.items = n.previous
        else delete s.notes[id]
        if (s.notes[id]) delete n.previous
        saveState(s)
      }
      if (op.startsWith('lock-')) {
        const j = Number(op.slice(5)),
          entry = n.items[j]
        if (entry.answer) throw Error('Nội dung đã khóa.')
        const answer = $('answer' + j).value.trim()
        if (!answer) throw Error('Nhập câu trả lời trước khi khóa.')
        n.previous = structuredClone(n.items)
        entry.answer = answer
        saveState(s)
      }
      savedNotes = JSON.stringify(s.notes[id])
      const rows = s.notes[id]?.items
        .map(
          ({ item, file, source, answer }, j) =>
            '<details open><summary>' +
            esc(item.title) +
            '</summary>' +
            '<small>' +
            esc(item.feature || source?.name || projectLabel()) +
            ' · ' +
            (answer ? 'Đã khóa' : 'Đã lưu') +
            '</small><p>' +
            esc(item.detail) +
            '</p>' +
            fold('Chi tiết', pretty(item)) +
            '<details><summary>' +
            esc(file) +
            ' · ' +
            esc(item.source) +
            '</summary>' +
            pretty(source) +
            '</details>' +
            (!answer ? button('remove-' + j, 'Xóa đề xuất') : '') +
            (answer
              ? '<p>🔒 ' + esc(answer) + '</p>'
              : [1, 3].includes(tab)
                ? '<label>' +
                  (tab === 3 ? 'Câu trả lời VH' : 'Lựa chọn BA / Khác') +
                  '<input id="ai-answer' +
                  j +
                  '"></label>' +
                  button('lock-' + j, 'Ghi nhận và khóa')
                : '') +
            '</details>',
        )
        .join('')
      return view(
        tabsAI(true) +
          '<h2>Đề xuất · ' +
          templates[tab].name +
          '</h2><p>Ghi chú cục bộ cho phiên bản này. Cập nhật quyết định chính thức trong biểu mẫu nghiệp vụ.</p>' +
          (rows || 'Chưa có đề xuất cho phiên bản này.') +
          (s.notes[id]?.previous
            ? button('undo', 'Khôi phục phiên bản trước')
            : '') +
          fold('Phiên bản và bước khác', archive(s.notes, id)),
        '',
        'history',
      )
    }
    if (
      r &&
      [
        'cancel',
        'retry',
        'copy',
        'sent',
        'validate',
        'apply',
        'enter',
        'raw',
      ].includes(op) &&
      current !== r.ids.requestId
    )
      throw Error('Yêu cầu đã đổi ở tab khác. Mở lại Yêu cầu.')
    if (op === 'cancel' && r) {
      if (!confirm('Từ chối kết quả và đóng yêu cầu này?')) return
      finish(
        s,
        ['Timeout', 'Stale'].includes(r.status) ? r.status : 'Cancelled',
      )
      return dispatch('history')
    }
    if (r && op === 'retry') {
      if (!confirm('Đóng yêu cầu cũ và tạo mã mới?')) return
      const step = r.tab
      if (step !== -1 && tab !== step)
        throw Error(
          'Mở lại bước ' +
            templates[step].name +
            ' để thử lại hoặc hủy yêu cầu.',
        )
      finish(
        s,
        ['Timeout', 'Stale'].includes(r.status) ? r.status : 'Cancelled',
      )
      return dispatch(step === -1 ? 'test' : 'work')
    }
    if (!r) {
      if (!['work', 'test'].includes(op))
        throw Error('Yêu cầu đã đóng. Mở lại Yêu cầu.')
      const i = op === 'test' ? -1 : tab

      if (i !== -1 && (!d || i === 7)) return dispatch('home')
      if (!validURL(c.url)) {
        if (i !== -1) pending = { tab, order: d }
        return settings(c, true)
      }
      requireURL(c.url)
      const { version, storage } = await snapshot(i)
      const projectId =
        i === -1
          ? 'TEST'
          : String(
              d.projectId ||
                'local-' + (await hash(d.file || 'Order')).slice(0, 16),
            )
      const ids = {
        schemaVersion: '1.0',
        requestId: crypto.randomUUID(),
        projectId,
        orderVersion: version,
        step: templates[i].id,
      }
      s.active = {
        ids,
        storage,
        tab: i,
        file: i === -1 ? 'TEST' : projectLabel(),
        url: c.url,
        created: Date.now(),
        status: 'Awaiting Confirmation',
        provider: 'Manual',
        model: c.model,
        mode: c.mode,
        verifiedModel: null,
        verifiedMode: null,
      }
      saveState(s)
      return dispatch('work')
    }
    const i = r.tab,
      snap = await snapshot(i)
    current = r.ids.requestId
    const controls =
      button('cancel', 'Từ chối / Hủy') + button('retry', 'Thử lại với mã mới')
    if (
      snap.version !== r.ids.orderVersion ||
      snap.storage !== r.storage ||
      c.url !== r.url ||
      r.status === 'Stale'
    ) {
      r.status = 'Stale'
      saveState(s)
      return view(
        '<p>Order hoặc dự án đã đổi. Không áp dụng kết quả cũ.</p>' + controls,
      )
    }
    if (i !== -1 && i !== tab)
      return view(
        '<p>Đang có yêu cầu ở bước ' +
          templates[i].name +
          '. Quay lại bước này để tiếp tục.</p>' +
          button('cancel', 'Hủy yêu cầu'),
      )
    requireURL(c.url)
    const expired =
      r.sent &&
      r.status !== 'Awaiting Review' &&
      Date.now() - r.sent > c.timeout * 1000
    if (expired) {
      r.status = 'Timeout'
      saveState(s)
      return view(
        '<p>Quá thời gian chờ. Kiểm tra hội thoại trước khi thử lại.</p>' +
          controls,
      )
    }
    const data = input(d, i, lib),
      text = prompt(r, data)
    const fingerprint = await hash(text)
    if (
      (i !== -1 &&
        (snap.raw !== JSON.stringify(d) ||
          snap.stored !== (localStorage.order || ''))) ||
      (r.fingerprint && r.fingerprint !== fingerprint)
    ) {
      r.status = 'Stale'
      saveState(s)
      return view(
        '<p>Nguồn tham chiếu đã thay đổi. Tạo yêu cầu mới.</p>' + controls,
      )
    }
    if (!r.fingerprint) {
      r.fingerprint = fingerprint
      saveState(s)
    }
    if (text.length > 180000)
      return view(
        '<p>Dữ liệu vượt 180.000 ký tự. Thu gọn Order trước khi thử lại.</p>' +
          controls,
      )
    const draft = drafts.get(current) || {}
    draft.preview = text
    drafts.set(current, draft)
    if (
      (op === 'copy' || op === 'sent' || op === 'enter') &&
      !r.sent &&
      !$('target')?.checked
    )
      throw Error(
        'Kiểm tra lại Project, URL, model và Instant trong Edge rồi đánh dấu xác nhận thủ công.',
      )
    if (i !== -1 && tab !== i) throw Error('Bước vừa đổi. Mở lại yêu cầu.')
    if (op === 'copy' || op === 'raw') {
      if (
        op === 'copy' &&
        c.confirm &&
        !confirm('Đã xem dữ liệu và đồng ý sao chép để tự gửi?')
      )
        return

      if (op === 'raw') return navigator.clipboard.writeText($('raw').value)
      try {
        await navigator.clipboard.writeText(text)
      } catch {
        $('prompt').parentElement.open = true
        $('prompt').select()
        $('prompt').scrollIntoView({ block: 'center' })
        throw Error(
          'Không thể sao chép tự động. Nhấn Ctrl+C để sao chép prompt, rồi mở ChatGPT.',
        )
      }
      r.copied = true
      r.userCheckedTarget = true
      saveState(s)
      draft.checked = true
      window.open(c.url, '_blank', 'noopener,noreferrer')
      return dispatch('work')
    }
    if ((op === 'sent' || op === 'enter') && !r.sent) {
      r.userCheckedTarget = !!$('target')?.checked
      r.sent = Date.now()
      r.status = 'Awaiting Response'
      saveState(s)

      return dispatch('work')
    }
    if (op === 'enter') return dispatch('work')
    const resume =
      op === 'work' &&
      r.status === 'Awaiting Review' &&
      draft.response &&
      (!draft.raw || draft.raw === draft.response) &&
      !draft.edit
    if (resume || ['validate', 'apply'].includes(op)) {
      const raw = resume ? draft.response : $('raw').value
      if (raw.length > 120000)
        throw Error(
          'Phản hồi dài hơn 120.000 ký tự. Hãy kiểm tra lại nội dung.',
        )
      draft.response = raw
      let obj
      try {
        obj = validate(
          raw
            .trim()
            .replace(/^\x60{3}(?:json)?\s*\n([\s\S]*?)\n\s*\x60{3}$/i, '$1'),
          r,
          data,
        )
      } catch (e) {
        if ($('copyError')) $('copyError').hidden = false
        r.validation = 'FAIL'
        r.status = 'Awaiting Response'
        r.error = e.message
        saveState(s)
        throw e
      }
      r.validation = 'PASS'
      delete r.error
      r.status = 'Awaiting Review'
      saveState(s)
      if (op === 'apply') {
        if (review !== raw || !$('verified').checked)
          throw Error(
            'Kiểm tra lại JSON và xác nhận đúng hội thoại, nguồn và nghiệp vụ.',
          )
        const selected = obj.data.items.filter((_, j) => $('pick' + j).checked)
        if (!selected.length) throw Error('Chọn ít nhất một mục.')
        const id = noteKey(r),
          previous = s.notes[id]?.items || []
        if (
          selected.some((item) =>
            previous.some(
              (x) =>
                x.item.title === item.title && x.item.source === item.source,
            ),
          )
        )
          throw Error(
            'Đề xuất trùng với mục đã lưu. Bỏ chọn mục trùng hoặc kiểm tra phiên bản trước.',
          )
        const items = selected.map((item) => ({
          item,
          file: data.file,
          source: data.sources[item.source],
        }))
        s.notes[id] = { previous, items: [...previous, ...items] }
        draft.applied = selected.map((x) => x.title)
        r.appliedCount = selected.length
        finish(s, 'Completed')
        return tab === i ? dispatch('notes') : dispatch('history')
      }
      review = raw

      const groups = Object.groupBy(
        obj.data.items.map((item, j) => ({ item, j })),
        ({ item }) =>
          item.category ||
          item.classification ||
          item.feature ||
          item.issue ||
          templates[i].name,
      )
      const list = Object.entries(groups)
        .map(
          ([
            name,
            entries,
          ]) => `<details open><summary>${esc(name)} · ${entries.length}</summary>
        ${entries
          .map(({ item, j }) => {
            const exists = s.notes[noteKey(r)]?.items.some(
              (x) =>
                x.item.title === item.title && x.item.source === item.source,
            )
            const { title, detail, source, ...rest } = item
            return `<label><input id="ai-pick${j}" type="checkbox" ${exists ? 'disabled' : ''}> ${esc(title)}${exists ? ' · Đã lưu' : ''}</label>
          <p>${esc(detail)}</p>${fold(
            'Nguồn ' + esc(source) + ' và thay đổi đề xuất',
            pretty(data.sources[source]) +
              '<dl>' +
              Object.entries(rest)
                .map(([k, v]) => row(fieldNames[k] || k, v))
                .join('') +
              '</dl>',
          )}`
          })
          .join('')}</details>`,
        )
        .join('')
      const messages = (label, items) =>
        items.length
          ? '<h3>' +
            label +
            ' · ' +
            items.length +
            '</h3><ul>' +
            items.map((x) => '<li>' + esc(x) + '</li>').join('') +
            '</ul>'
          : ''
      const warnings =
        messages('Cảnh báo', obj.warnings) +
        messages('Câu hỏi cần xác nhận', obj.unresolvedQuestions)
      const canApply = obj.data.items.some(
        (item) =>
          !s.notes[noteKey(r)]?.items.some(
            (x) => x.item.title === item.title && x.item.source === item.source,
          ),
      )
      view(
        steps(2) +
          `<section id="ai-review"><h2>Rà soát kết quả · ${obj.data.items.length}</h2>
        ${warnings}${canApply ? '' : '<p>Không có đề xuất mới để áp dụng.</p>'}
        ${i === -1 || !canApply ? '' : button('all', 'Chọn tất cả') + button('none', 'Bỏ chọn')}${list}
        ${fold('Xem phản hồi gốc', '<textarea aria-label="Phản hồi gốc" readonly id="ai-raw"></textarea>')}
        ${button('revise', 'Sửa phản hồi')}
        ${i === -1 || !canApply ? '' : '<label><input type="checkbox" id="ai-verified"> Tôi đã đối chiếu nguồn và quyết định BA/VH. Chỉ lưu vào Đề xuất của phiên bản này.</label>'}</section>`,
        (canApply ? button('cancel', 'Từ chối') : '') +
          (i === -1 || !canApply
            ? button(
                'done',
                i === -1 ? 'Hoàn tất kiểm thử' : 'Hoàn tất rà soát',
                true,
              )
            : button('apply', 'Áp dụng lựa chọn', true)),
      )
      if (draft.review === raw)
        for (const id of draft.picks || []) {
          const box = document.getElementById(id)
          if (box && !box.disabled) box.checked = true
        }
      draft.edit = false
      draft.review = raw
      $('raw').value = raw
      return
    }
    if (
      op === 'done' &&
      (i === -1 || !$('verified')) &&
      r.validation === 'PASS' &&
      current === r.ids.requestId &&
      review === $('raw').value
    ) {
      finish(s, 'Completed')
      return dispatch('history')
    }

    if (op === 'revise') draft.edit = true
    review = null
    const waiting = r.copied && !r.sent
    const entering = !!r.sent
    const identity = `<h2>${i === 0 ? 'Phân tích Order' : templates[i].name}</h2><p>${esc(r.file || data.file)} </p><p class="state">${esc(c.model)} · ${esc(c.mode)} · Thủ công</p>`
    const preview =
      fold('Xem dữ liệu gửi AI', pretty(data)) +
      fold(
        'Xem prompt đầy đủ',
        '<textarea aria-label="Prompt đầy đủ" readonly id="ai-prompt"></textarea>',
      )
    const target = `<label><input type="checkbox" id="ai-target" ${(draft.checked ?? r.userCheckedTarget) ? 'checked' : ''}> Tôi đã kiểm tra đúng ${esc(c.project)}, hội thoại, ${esc(c.model)} và Instant trên ChatGPT.</label>`
    const tools = fold('Tùy chọn yêu cầu', controls)
    if (entering) {
      view(
        steps(2) +
          identity +
          `<label for="ai-raw">Dán kết quả JSON từ ChatGPT</label>
      <textarea id="ai-raw" maxlength="120000" placeholder="Dán toàn bộ phản hồi…"></textarea>
      ${button('paste', 'Dán từ clipboard')}${button('erase', 'Xóa nội dung')}${button('raw', 'Sao chép phản hồi')}
      <button id="ai-copyError" hidden data-action="copyError">Sao chép thông báo lỗi</button>` +
          link(c.url) +
          preview +
          tools,
        button('validate', 'Kiểm tra kết quả', true),
      )
      $('raw').value = draft.raw ?? draft.response ?? ''
      if (!draft.response && r.validation)
        $('error').textContent =
          'Dán lại phản hồi để tiếp tục. JSON gốc chỉ được giữ trong phiên trước.'
      $('raw').oninput = (e) => {
        draft.raw = e.target.value
        $('error').textContent = ''
        $('copyError').hidden = true
      }
    } else {
      view(
        steps(waiting ? 1 : 0) +
          identity +
          (waiting
            ? `<h3>Đang chờ kết quả từ ChatGPT</h3><p>Prompt đã được sao chép. Nếu tab mới bị chặn, hãy mở ChatGPT bên dưới.</p>
      <ol><li>Đăng nhập và kiểm tra ${esc(c.model)} · ${esc(c.mode)}.</li><li>Dán và gửi prompt.</li><li>Sao chép phản hồi JSON.</li><li>Quay lại đây để nhập kết quả.</li></ol>`
            : `<h3>Nội dung phân tích</h3>${i === 0 ? '<ul class="scope"><li>' + d.features.length + ' chức năng trong Order</li><li>Điều kiện, quy tắc và phần thưởng</li><li>Thông tin còn thiếu và mâu thuẫn</li><li>Câu hỏi cần xác nhận VH</li></ul>' : '<p>' + esc(templates[i].instruction) + '</p>'}
      ${i === 6 ? '<p>Chỉ tự đính kèm ảnh được phép trên ChatGPT.</p>' : ''}`) +
          preview +
          link(c.url) +
          target +
          tools,
        waiting
          ? button('enter', 'Nhập kết quả', true)
          : button('sent', 'Tôi đã gửi') +
              button('copy', 'Sao chép &amp; mở ChatGPT', true),
      )
      $('target').onchange = (e) => (draft.checked = e.target.checked)
    }
    $('prompt').value = text
  }
  const fieldNames = {
    classification: 'Phân loại',
    confidence: 'Độ tin cậy',
    quote: 'Trích dẫn',
    question: 'Câu hỏi',
    options: 'Lựa chọn',
    recommendation: 'Khuyến nghị',
    basis: 'Căn cứ',
    impact: 'Ảnh hưởng',
    state: 'Trạng thái',
    feature: 'Chức năng',
    reason: 'Lý do',
    priority: 'Ưu tiên',
    rules: 'Quy tắc',
    condition: 'Điều kiện',
    exception: 'Ngoại lệ',
    display: 'Hiển thị',
    field: 'Trường',
    value: 'Giá trị',
    defaultValue: 'Mặc định',
    behavior: 'Hành vi',
    issue: 'Vấn đề',
    category: 'Nhóm',
  }
  const steps = (index) =>
    '<ol class="steps">' +
    ['Chuẩn bị', 'Gửi yêu cầu', 'Nhận kết quả']
      .map(
        (x, j) =>
          `<li ${j === index ? 'aria-current="step"' : ''}>${j + 1}. ${x}</li>`,
      )
      .join('') +
    '</ol>'
  function run(op) {
    return navigator.locks
      .request(key, () => dispatch(op))
      .catch((e) => {
        const msg =
          e.name === 'QuotaExceededError'
            ? 'Bộ nhớ đầy. Sao lưu ZIP và giải phóng dung lượng.'
            : e.name === 'Error'
              ? e.message
              : 'Không thể thực hiện. Kiểm tra quyền lưu trữ và clipboard.'
        if (panel.open) {
          $('error').textContent = msg
          panel.scrollTop = 0
        } else alert(msg)
      })
  }
  panel.addEventListener('input', (e) => {
    if (e.target.id.startsWith('ai-answer'))
      answers.set(panel.dataset.notes + e.target.id, e.target.value)
  })
  panel.onclick = (e) => {
    if (e.target.dataset.action) run(e.target.dataset.action)
  }
  window.addEventListener('storage', (e) => {
    if (e.key === key || e.key === null) {
      pruneDrafts(read())
      header()
    }
  })
  header()
  function apiHeaders() {
    if (!paid()) throw Error('Chưa bật OpenAI API trong Thiết lập kết nối AI.')
    const c = read().config
    return {
      'X-BA-Paid': 'approved',
      'X-BA-Timeout': String(c.timeout),
      'X-BA-Retries': String(c.retries),
    }
  }
  return { run, paid, apiHeaders }
})()
