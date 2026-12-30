let saveState = 'Chưa lưu',
  undoMeta,
  project,
  view = {},
  delay
const labels = {
  Reuse: 'Tái sử dụng',
  Configure: 'Cấu hình',
  Modify: 'Điều chỉnh',
  New: 'Tạo mới',
  EXTRACTED: 'Từ Order',
  INHERITED: 'Đã liên kết',
  SUGGESTED: 'Đề xuất',
  CONFIRMED: 'Đã xác nhận',
  NOT_APPLICABLE: 'Ngoài phạm vi',
}
const normalizeText = (x) =>
  String(x ?? '')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .replaceAll('đ', 'd')
const contains = (x, q) => normalizeText(x).includes(normalizeText(q))
const active = (f) => f.status !== 'NOT_APPLICABLE'
function remember(patch) {
  Object.assign(view, patch)
  try {
    localStorage['ba.view.' + project] = JSON.stringify(view)
  } catch (e) {
    msg.textContent = 'Không lưu được vị trí • ' + e.message
  }
}
function showSection(section) {
  remember({ section })
  tab = 0
  render()
  window.scrollTo(0, 0)
}
function classify() {
  const groups = [[], [], [], []],
    seen = new Set()
  function put(id, g, text, i = -1, source = '') {
    if (!seen.has(id)) {
      groups[g].push({ text, i, source })
      seen.add(id)
    }
  }
  for (const k of ['Tên', 'Bắt đầu', 'Kết thúc', 'Nền tảng']) {
    const x = d.meta[k]
    if (!x?.value?.trim() || (x.source === 'Tên file' && !x.changedAt))
      put(k, 0, k)
  }
  d.features.forEach((f, i) => {
    if (!active(f)) return
    for (const q of visible(f).filter(pending))
      put(
        f.uid + '/' + q.id,
        q.state === 'conflict' ? 3 : q.state === 'waiting' ? 1 : 2,
        f.name + ' • ' + q.label,
        i,
        q.source,
      )
  })
  for (const x of d.issues) {
    if (x.answer?.trim()) continue
    const i = x.owner ? d.features.findIndex((f) => f.uid === x.owner) : -1
    if (
      x.owner &&
      (i < 0 ||
        !active(d.features[i]) ||
        (x.field !== 'summary' &&
          !visible(d.features[i]).some((q) => q.id === x.field)))
    )
      continue
    if (
      groups[0].some((y) =>
        x.question.startsWith('Xác nhận ' + y.text + ' hoặc'),
      )
    )
      continue
    put(
      x.owner ? x.owner + '/' + x.field : x.id || x.question + '|' + x.source,
      x.referenceTurns != null ||
        x.conflict ||
        /mâu thuẫn|khác 100%/i.test(x.question)
        ? 3
        : 1,
      x.question,
      i,
      x.source,
    )
  }
  return groups
}
function workflow(tabs) {
  const id = d.projectId || d.file + '-' + (d.features[0]?.uid || '')
  if (project !== id) {
    project = id
    undoMeta = null
    if (savedOrder === JSON.stringify(d)) saveState = 'Đã lưu'
    try {
      view = JSON.parse(localStorage['ba.view.' + id] || '{}')
    } catch (e) {
      view = {}
      msg.textContent = e.message
    }
  }
  const g = classify(),
    fs = d.features.filter(active),
    done = fs.length && fs.every((f) => f.status === 'CONFIRMED')
  const states = [
    g[0].length || g[3].length ? 2 : d.sheets.length ? 3 : 1,
    done ? 3 : g[2].length ? 2 : 1,
    fs.length && fs.every((f) => f.reference || f.compared)
      ? 3
      : fs.some((f) => f.reference || f.compared)
        ? 1
        : 0,
    g[1].length || g[3].length ? 2 : d.decisions?.length ? 3 : 0,
    d.reviewer ? 1 : 0,
    done ? 3 : 0,
    d.screens?.length ? (d.screens.every((s) => s.skip || s.stamp) ? 3 : 1) : 0,
  ]
  return (
    '<h1>' +
    esc(
      d.meta['Tên'].source === 'Tên file' && !d.meta['Tên'].changedAt
        ? 'Landing chưa đặt tên'
        : d.meta['Tên'].value || 'Chưa xác định',
    ) +
    '</h1><small>' +
    esc(
      [d.file?.match(/\bT\d{3,}\b/i)?.[0], d.meta['Loại']?.value, saveState]
        .filter(Boolean)
        .join(' • '),
    ) +
    '</small>' + (tab === 0 ? '' : ' <button onclick="StudioAI.run(\'work\')">Phân tích thêm với AI</button>') + '<nav>' +
    [0, 2, 1, 3, 6, 5, 4]
      .map((i, j) => {
        const n = states[i] || Number(tab === i)
        return (
          '<button title="' +
          ['Chưa thực hiện', 'Đang thực hiện', 'Cần xử lý', 'Hoàn thành'][n] +
          '" ' +
          (tab === i ? 'class=on aria-current=step' : '') +
          ' onclick="go(' +
          i +
          ')"><span>' +
          ['○', '◐', '!', '✓'][n] +
          '</span>' +
          (j + 1) +
          ' • ' +
          tabs[i] +
          '</button>'
        )
      })
      .join('') +
    '</nav>'
  )
}
function go(i) {
  remember({ ['scroll' + tab]: window.scrollY })
  tab = i
  render()
  window.scrollTo(0, view['scroll' + i] || 0)
}
function modal(html, submit) {
  const el = document.createElement('dialog')
  el.innerHTML =
    '<form>' +
    html +
    '<p class=row>' +
    (submit ? '<button class=on>Lưu</button>' : '') +
    '<button type=button onclick="this.closest(\'dialog\').close()">' +
    (submit ? 'Hủy' : 'Đóng') +
    '</button></p></form>'
  el.onclose = () => el.remove()
  el.firstChild.onsubmit = async (e) => {
    e.preventDefault()
    try {
      if (submit) {
        await submit(new FormData(e.target))
        el.close()
      }
    } catch (err) {
      el.querySelector('output').textContent = err.message
    }
  }
  el.firstChild.append(document.createElement('output'))
  document.body.append(el)
  el.showModal()
  return el
}
function editMeta(i) {
  const k = Object.keys(d.meta)[i],
    x = d.meta[k],
    v = x.value
  let html = '<input name=v value="' + esc(v) + '">'
  if (['Bắt đầu', 'Kết thúc', 'Mở trang'].includes(k))
    html +=
      '<input aria-label="Chọn ngày" type=date onchange="this.previousSibling.value=this.value.split(\'-\').reverse().join(\'/\')">'
  if (k === 'Loại')
    html +=
      '<select aria-label="Loại Landing" onchange="this.previousSibling.value=this.value"><option value="">Khác</option>' +
      [
        'Landing sự kiện',
        'Landing VIP',
        'Server mới',
        'Đăng ký sớm',
        'Minigame',
      ]
        .map((t) => '<option>' + t + '</option>')
        .join('') +
      '</select>'
  if (k === 'Nền tảng')
    html +=
      '<div>' +
      ['Web PC', 'Mobile Web', 'Android', 'iOS']
        .map(
          (t) =>
            '<label><input type=checkbox value="' +
            t +
            '" ' +
            (v.split(', ').includes(t) ? 'checked' : '') +
            ' onchange="togglePlatform(this)"> ' +
            t +
            '</label>',
        )
        .join('') +
      '</div>'
  modal(
    '<h3>' +
      esc(k) +
      '</h3><label>Giá trị' +
      html +
      '</label>' +
      (x.original != null
        ? '<p>Gốc • ' +
          esc(x.original) +
          ' <button type=button onclick="this.form.elements.v.value=d.meta[Object.keys(d.meta)[' +
          i +
          ']].original">Khôi phục gốc</button></p>'
        : '') +
      (x.changedAt ? '<small>BA • ' + esc(x.changedAt) + '</small>' : ''),
    (data) => {
      if (v === data.get('v')) return
      undoMeta = [k, { ...x }]
      Object.assign(x, {
        value: data.get('v'),
        changedAt: new Date().toISOString(),
        changedBy: 'BA',
        confirmed: false,
      })
      save()
      render()
    },
  )
}
function togglePlatform(el) {
  const input = el.form.elements.v,
    set = new Set(input.value.split(/,\s*/).filter(Boolean))
  if (el.checked) set.add(el.value)
  else set.delete(el.value)
  input.value = [...set].join(', ')
}
function facts() {
  const keys = Object.keys(d.meta),
    time = ['Mở trang', 'Bắt đầu', 'Kết thúc']
  return ['Thông tin Landing', 'Thời gian triển khai', 'Phạm vi triển khai']
    .map((title, j) => {
      const list = keys.filter(
        (k) => (time.includes(k) ? 1 : k === 'Nền tảng' ? 2 : 0) === j,
      )
      return !list.length
        ? ''
        : '<article><h3>' +
            title +
            '</h3><div class=grid>' +
            list
              .map((k) => {
                const x = d.meta[k],
                  i = keys.indexOf(k)
                return (
                  '<div class=fact>' +
                  sourceLink(x.source) +
                  '<button data-key="' +
                  esc(k) +
                  '" data-meta="' +
                  i +
                  '" onclick="editMeta(' +
                  i +
                  ')">' +
                  (x.value ? 'Sửa' : 'Bổ sung') +
                  '</button><small>' +
                  esc(k) +
                  '</small><strong>' +
                  (esc(x.value) || '<mark>Chưa xác định</mark>') +
                  '</strong></div>'
                )
              })
              .join('') +
            '</div></article>'
    })
    .join('')
}
const categoryCache = new WeakMap()
function sheetHas(s, c) {
  if (!categoryCache.has(s))
    categoryCache.set(
      s,
      normalizeText(
        [
          s.name,
          ...Object.values(s.rows)
            .flat()
            .map((x) => x.value),
        ].join('\n'),
      ),
    )
  return categoryCache.get(s).includes(normalizeText(c))
}
function orderPage() {
  const g = classify(),
    n = d.features.filter(active).length
  const sections = {
    home: 'Tổng quan',
    info: 'Thông tin Landing',
    features: 'Chức năng • ' + n,
    missing: 'Thiếu thông tin • ' + g[0].length,
    waiting: 'Cần xác nhận VH • ' + g[1].length,
    config: 'Chưa cấu hình • ' + g[2].length,
    conflict: 'Mâu thuẫn • ' + g[3].length,
    excel: 'Nguồn Excel • ' + d.sheets.length,
  }
  const categories = ['Nhiệm vụ', 'Điều kiện', 'Phần thưởng', 'Thể lệ']
  for (const c of categories)
    if (d.sheets.some((s) => sheetHas(s, c))) sections[c] = c
  const key = Object.hasOwn(sections, view.section) ? view.section : 'home'
  const idx = ['missing', 'waiting', 'config', 'conflict'].indexOf(key)
  const stats = [
    'Tổng số sheet',
    'Chức năng phát hiện',
    'Thông tin cần bổ sung',
    'Mâu thuẫn',
  ]
    .map(
      (t, i) =>
        '<button onclick="showSection(\'' +
        ['excel', 'features', 'missing', 'conflict'][i] +
        '\')">' +
        t +
        '<b>' +
        [d.sheets.length, n, g[0].length, g[3].length][i] +
        '</b></button>',
    )
    .join('')
  const rail =
    '<aside class=rail><input aria-label="Tìm mục" placeholder="Tìm mục…" oninput="filterRail(this)"><details open><summary>Order</summary>' +
    Object.entries(sections)
      .map(
        ([k, t]) =>
          '<button class="' +
          (key === k ? 'on' : '') +
          '" onclick="showSection(\'' +
          k +
          '\')">' +
          t +
          '</button>',
      )
      .join('') +
    '</details></aside>'
  let body
  if (idx >= 0)
    body =
      '<article><h3>' +
      sections[key] +
      '</h3>' +
      (g[idx]
        .map(
          (x) =>
            '<p>' +
            esc(x.text) +
            ' ' +
            sourceLink(x.source) +
            ' <button onclick="' +
            (x.i >= 0
              ? 'focusFeature(' + x.i + ')'
              : idx === 0
                ? "showSection('info')"
                : 'go(3)') +
            '">Xử lý</button></p>',
        )
        .join('') || '<p>Không còn mục cần xử lý.</p>') +
      '</article>'
  else if (key === 'features') body = featureTable(g.flat())
  else if (key === 'excel' || categories.includes(key))
    body = viewer(key === 'excel' ? null : key)
  else body = facts() + (key === 'home' ? businessTables() : '')
  return (
    '<div class=stats>' +
    stats +
    '</div><div class=workspace>' +
    rail +
    '<div class=panel>' +
    body +
    '</div></div><div class="bar row"><span class=push data-save>' +
    saveState +
    '</span>' +
    (undoMeta
      ? '<button onclick="d.meta[undoMeta[0]]=undoMeta[1];undoMeta=null;save();render()">Hoàn tác</button>'
      : '') +
    '<button onclick="restore()">Đổi sang bản trước</button><button onclick="ai()">Phân tích thêm với AI</button><button class=on onclick="go(2)">Tiếp tục đối chiếu</button></div>'
  )
}
function filterRail(input) {
  for (const b of input.parentNode.querySelectorAll('button'))
    b.hidden = !contains(b.textContent, input.value)
}
