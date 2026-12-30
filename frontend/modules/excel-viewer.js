let returnPoint
function sourceLink(src) {
  const match = /S(\d+)!([A-Z]+\d+)(?::([A-Z]+\d+))?/.exec(src)
  if (!match || !d.sheets[match[1] - 1]) return ''
  const [, s, a, b = a] = match
  return (
    '<button class=minor title="' +
    esc(d.sheets[s - 1].name + ' • ' + a + ':' + b) +
    '" onclick="jump(' +
    (s - 1) +
    ",'" +
    a +
    "','" +
    b +
    '\')">Nguồn</button>'
  )
}
function jump(sheet, a, b) {
  returnPoint = { project, tab, view: { ...view }, y: window.scrollY }
  remember({
    section: 'excel',
    sheet,
    raw: true,
    start: Math.floor((parseInt(a.match(/\d+/)[0]) - 1) / 60) * 60,
    a,
    b,
    q: '',
    all: false,
    col: Math.floor((colOf(a) - 1) / 30) * 30,
  })
  tab = 0
  render()
  document
    .querySelector('.hit')
    ?.scrollIntoView({ block: 'center', inline: 'center' })
}
function backSource() {
  const r = returnPoint
  view = {}
  remember(r.view)
  tab = r.tab
  returnPoint = null
  render()
  window.scrollTo(0, r.y)
}
function colOf(a) {
  return [...a.replace(/\d/g, '')].reduce(
    (v, c) => v * 26 + c.charCodeAt(0) - 64,
    0,
  )
}
function letter(n) {
  return n
    ? letter(Math.floor((n - 1) / 26)) +
        String.fromCharCode(65 + ((n - 1) % 26))
    : ''
}
function rowOf(a) {
  return Number(a.replace(/\D/g, ''))
}
function copyValue(value) {
  navigator.clipboard.writeText(value).then(
    () => (msg.textContent = 'Đã sao chép'),
    (e) => (msg.textContent = e.message),
  )
}
function cellText(c) {
  if (!c) return ''
  const link = /^https?:\/\/[^\s]+$/i.test(c.link || '')
    ? '<a target="_blank" rel="noopener noreferrer" href="' +
      esc(c.link) +
      '">Mở liên kết</a>'
    : esc(c.link)
  return (
    esc(c.value).replace(/^[-*] /gm, '• ') +
    (c.comment ? '<small>Ghi chú • ' + esc(c.comment) + '</small>' : '') +
    (link ? '<br>' + link : '')
  )
}
// Continue only the immediately preceding checkbox block, in the same columns.
function flagPairs(row, previous = new Set()) {
  const flags = new Map()
  const header = row.findIndex((x) =>
    /^(nền tảng|thành phần|hiệu ứng|checkbox)/i.test(x.value.trim()),
  )
  const from = header >= 0 ? header + 1 : 0
  const text = row
    .slice(from)
    .map((x) => x.value)
    .join(' ')
  if (
    header < 0 &&
    /(mệnh giá|xác suất|số lượng|số ngày|giới hạn|STT)/i.test(text)
  )
    return flags
  for (let i = from; i < row.length - 1; i++) {
    const x = row[i],
      y = row[i + 1],
      col = colOf(x.cell)
    if (
      !/^(0|1|True|False)$/.test(x.value) ||
      colOf(y.cell) !== col + 1 ||
      !/^\p{L}/u.test(y.value)
    )
      continue
    if (
      header < 0 &&
      !previous.has(col) &&
      !(col >= 3 && /tiêu đề|nút |checkbox/i.test(text))
    )
      continue
    flags.set(i, /^(1|True)$/.test(x.value))
  }
  if (
    header < 0 &&
    flags.size < 2 &&
    ![...flags.keys()].every((j) => previous.has(colOf(row[j].cell)))
  )
    flags.clear()
  return flags
}
const blocks = new WeakMap()
function businessRows(s) {
  if (blocks.has(s)) return blocks.get(s)
  let cols = new Set(),
    last = -1
  const rows = Object.entries(s.rows).map(([n, r]) => {
    const flags = flagPairs(r, +n === last + 1 ? cols : new Set())
    last = +n
    cols = new Set([...flags.keys()].map((j) => colOf(r[j].cell)))
    const title = r.find((c) =>
      /^(nhiệm vụ|thành phần|điều kiện|hiệu ứng|hình thức trả thưởng|thể lệ|ghi chú|phần thưởng|mốc VIP|gói nạp|tỷ lệ)/i.test(
        c.value.trim(),
      ),
    )
    return { r, flags, title }
  })
  blocks.set(s, rows)
  return rows
}
function businessTables() {
  return d.tables
    .map((t) => {
      const sum = t.rows.reduce(
        (v, r) =>
          v + Number(String(r.at(-1)).replace('%', '').replace(',', '.')),
        0,
      )
      const headers =
        {
          'Gói nạp': ['Mệnh giá', 'Giới hạn', 'Số lượt'],
          'Mốc VIP': ['Mốc', 'Điều kiện', 'Tên', 'Quà'],
          'Xác suất': ['Quà', 'Giới hạn', 'Loại', 'Tỷ lệ'],
        }[t.title] || []
      return (
        '<details><summary>' +
        esc(t.title) +
        ' • ' +
        t.rows.length +
        '</summary>' +
        (t.title === 'Xác suất'
          ? '<p class="' +
            (Math.abs(sum - 100) < 1e-5 ? '' : 'notice') +
            '">Tổng tỷ lệ ' +
            (Number.isFinite(sum)
              ? Number(sum.toFixed(6)) + '%'
              : 'Không xác định') +
            '</p>'
          : '') +
        '<input placeholder="Lọc bảng…" oninput="for(const r of this.nextSibling.querySelectorAll(\'tbody tr\'))r.hidden=!contains(r.textContent,this.value)"><div class=scroll><table class=sheet><thead><tr><th>Nguồn</th>' +
        headers.map((h) => '<th>' + h + '</th>').join('') +
        '</tr></thead><tbody>' +
        t.rows
          .map(
            (r) =>
              '<tr><td>' +
              sourceLink(r[0]) +
              '</td>' +
              r
                .slice(1)
                .map((v) => dataCell({ value: v }))
                .join('') +
              '</tr>',
          )
          .join('') +
        '</tbody></table></div></details>'
      )
    })
    .join('')
}
function dataCell(c, hit = false, span = '') {
  const v = c?.value ?? ''
  return (
    '<td ' +
    span +
    ' class="' +
    (hit ? 'hit' : v === '' ? 'missing' : /^[\d.,%]+$/.test(v) ? 'num' : '') +
    '" ' +
    (v !== ''
      ? 'tabindex=0 title="Sao chép" data-copy="' +
        esc(v) +
        '" onclick="copyValue(this.dataset.copy)" onkeydown="if(event.key===\'Enter\')this.click()"'
      : '') +
    '>' +
    cellText(c) +
    '</td>'
  )
}
function originalGrid(s) {
  const { start = 0, col = 0, a, b, q } = view,
    merges = new Map()
  let max = 1,
    width = 1
  for (const [n, row] of Object.entries(s.rows)) {
    max = Math.max(max, +n)
    for (const c of row) width = Math.max(width, colOf(c.cell))
  }
  for (const m of s.merged || []) {
    const [x, y = x] = m.split(':')
    max = Math.max(max, rowOf(y))
    width = Math.max(width, colOf(y))
    const top = Math.max(start + 1, rowOf(x)),
      left = Math.max(col + 1, colOf(x)),
      end = Math.min(start + 60, rowOf(y)),
      right = Math.min(col + 30, colOf(y))
    for (let i = top; i <= end; i++)
      for (let j = left; j <= right; j++)
        merges.set(
          letter(j) + i,
          i === top && j === left
            ? {
                cell: x,
                span:
                  'rowspan=' +
                  (end - top + 1) +
                  ' colspan=' +
                  (right - left + 1),
              }
            : false,
        )
  }
  const cols = Array.from(
    { length: Math.max(0, Math.min(width - col, 30)) },
    (_, j) => letter(col + j + 1),
  )
  let html =
    '<thead><tr><th>#</th>' +
    cols.map((l) => '<th>' + l + '</th>').join('') +
    '</tr></thead><tbody>'
  for (let i = start + 1; i <= Math.min(start + 60, max); i++) {
    html += '<tr><th>' + i + '</th>'
    for (const l of cols) {
      const pos = l + i,
        m = merges.get(pos)
      if (m === false) continue
      const addr = m?.cell || pos,
        c = s.rows[rowOf(addr)]?.find((x) => x.cell === addr)
      html += dataCell(
        c,
        (q && contains(c?.value, q)) ||
          (a &&
            i >= rowOf(a) &&
            i <= rowOf(b) &&
            colOf(pos) >= colOf(a) &&
            colOf(pos) <= colOf(b)),
        m?.span,
      )
    }
    html += '</tr>'
  }
  return [html + '</tbody>', max, width]
}
function excelChange(patch) {
  remember({ start: 0, col: 0, a: null, b: null, ...patch })
  document.querySelector('#viewer').outerHTML = viewer()
}
function viewer(category) {
  if (!d.sheets.length) return '<article>Chưa có sheet.</article>'
  if (category) {
    const named = d.sheets.findIndex((s) => contains(s.name, category))
    const sheet =
      named >= 0
        ? named
        : d.sheets.findIndex((s) =>
            Object.values(s.rows).some((r) =>
              r.some((x) => contains(x.value, category)),
            ),
          )
    remember({
      sheet,
      raw: false,
      q: named >= 0 ? '' : category,
      start: 0,
      col: 0,
      all: false,
    })
  }
  const i = d.sheets[view.sheet] ? view.sheet : 0
  const s = d.sheets[i],
    { raw, q = '', start = 0, col = 0, zoom = 100, all } = view
  let rows = '',
    max,
    width = 0
  if (raw) [rows, max, width] = originalGrid(s)
  else {
    const conflicts = new Set(
      classify()[3].flatMap((x) =>
        [...String(x.source).matchAll(/S(\d+)!([A-Z]+\d+)/g)]
          .filter((m) => +m[1] === i + 1)
          .map((m) => rowOf(m[2])),
      ),
    )
    const entries = businessRows(s).filter(
      ({ r }) =>
        r.some((c) => contains(c.value + ' ' + (c.comment || ''), q)) &&
        (view.hidden ||
          !(
            (r.length === 1 && /^(STT|\d+)$/i.test(r[0].value)) ||
            /^(nhập tên nhiệm vụ|ví dụ:|copy hình ảnh|nhập thông tin)/i.test(
              r[0].value,
            )
          )),
    )
    max = entries.length
    rows =
      '<thead><tr><th>Nguồn</th><th colspan=30>Nội dung nghiệp vụ</th></tr></thead>' +
      entries
        .slice(start, start + 60)
        .map(({ r, flags, title }) => {
          return (
            '<tr><td>' +
            (conflicts.has(rowOf(r[0].cell)) ? '<mark>Mâu thuẫn</mark>' : '') +
            sourceLink('S' + (i + 1) + '!' + r[0].cell + ':' + r.at(-1).cell) +
            '</td>' +
            r
              .map((c, j) =>
                flags.has(j)
                  ? '<td>' +
                    cellText(r[j + 1]) +
                    '<small class="' +
                    (flags.get(j) ? 'checked' : '') +
                    '">' +
                    (flags.get(j) ? '✓ Đã chọn' : '○ Chưa chọn') +
                    '</small>' +
                    esc(c.comment) +
                    '</td>'
                  : flags.has(j - 1)
                    ? ''
                    : c === title
                      ? '<td><b>' + cellText(c) + '</b></td>'
                      : dataCell(c, q && contains(c.value, q)),
              )
              .join('') +
            '</tr>'
          )
        })
        .join('')
  }
  let results = ''
  if (q && (all || raw)) {
    const hits = []
    d.sheets.forEach((sh, j) => {
      if (!all && j !== i) return
      for (const r of Object.values(sh.rows))
        for (const c of r)
          if (
            contains(c.value + ' ' + (c.comment || ''), q) &&
            /^[A-Z]+\d+$/.test(c.cell)
          )
            hits.push(
              '<button onclick="jump(' +
                j +
                ",'" +
                c.cell +
                "','" +
                c.cell +
                '\')">' +
                esc(sh.name) +
                ' • ' +
                c.cell +
                '</button>',
            )
    })
    results =
      '<p>' + hits.length + ' kết quả ' + hits.slice(0, 50).join(' ') + '</p>'
  }
  const imgs = (s.embedded || [])
    .map((x) =>
      /^[a-f0-9]{64}$/.test(x.hash)
        ? '<a href="/embedded/' +
          x.hash +
          '" target="_blank" rel=noopener><img loading=lazy src="/thumb/' +
          esc(x.hash) +
          '" alt="' +
          esc(x.cell) +
          '">' +
          esc(x.cell) +
          '</a>'
        : esc(x.error),
    )
    .join(' ')
  return (
    '<article id=viewer><div class=row><h3 class=push>Nguồn Excel</h3>' +
    (returnPoint?.project === project && returnPoint
      ? '<button onclick="backSource()">Quay lại</button>'
      : '') +
    '<button title="' +
    esc(d.file) +
    '" onclick="copyValue(d.file)">Sao chép tên tệp</button></div><small>' +
    esc(d.file) +
    '</small><div class=row><select aria-label="Sheet" onchange="excelChange({sheet:+this.value})">' +
    d.sheets
      .map(
        (sh, j) =>
          '<option value="' +
          j +
          '" ' +
          (i === j ? 'selected' : '') +
          '>' +
          esc(sh.name) +
          '</option>',
      )
      .join('') +
    '</select>' +
    ['Xem nghiệp vụ', 'Xem Excel gốc']
      .map(
        (t, j) =>
          '<button class="' +
          (!!raw === !!j ? 'on' : '') +
          '" onclick="excelChange({raw:' +
          !!j +
          '})">' +
          t +
          '</button>',
      )
      .join('') +
    '</div><input id=sheetQuery placeholder="Tìm trong sheet…" value="' +
    esc(q) +
    '" oninput="clearTimeout(delay);delay=setTimeout(()=>{if(this.isConnected){excelChange({q:this.value});document.querySelector(\'#sheetQuery\').focus()}},350)"><div class=row><label><input type=checkbox ' +
    (all ? 'checked' : '') +
    ' onchange="excelChange({all:this.checked})"> Toàn bộ workbook</label><label><input type=checkbox ' +
    (view.hidden ? 'checked' : '') +
    ' onchange="excelChange({hidden:this.checked})"> Hiện dòng hướng dẫn</label><label>Thu phóng <input type=range min=75 max=160 value="' +
    Number(zoom) +
    "\" oninput=\"remember({zoom:+this.value});document.querySelector('#viewer table').style.fontSize=this.value+'%'\"></label></div>" +
    results +
    imgs +
    '<div class=row>' +
    (start > 0
      ? '<button onclick="excelChange({start:view.start-60})">Trang trước</button>'
      : '') +
    (start + 60 < max
      ? '<button onclick="excelChange({start:(view.start||0)+60})">Trang sau</button>'
      : '') +
    (col
      ? '<button onclick="excelChange({col:view.col-30,start:view.start})">Cột trước</button>'
      : '') +
    (width > col + 30
      ? '<button onclick="excelChange({col:(view.col||0)+30,start:view.start})">Cột sau</button>'
      : '') +
    '</div><div class=scroll><table class=sheet style="font-size:' +
    Number(zoom) +
    '%">' +
    rows +
    '</table></div></article>'
  )
}
