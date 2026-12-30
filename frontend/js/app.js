function currentProject() {
  try {
    return JSON.parse(localStorage.order || 'null')
  } catch {
    return null
  }
}
let opening = 0
let d = currentProject(),
  lib = [],
  tab = 0,
  items = []
const esc = (v) =>
  String(v ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
let savedOrder = localStorage.order
function save() {
  try {
    if (localStorage.order !== savedOrder)
      throw Error('Dự án đã thay đổi ở tab khác. Tự lưu đã dừng.')
    const raw = JSON.stringify(d)
    localStorage.order = raw
    savedOrder = raw
    globalThis.Shared?.schedule()
    saveState = 'Đã lưu'
    document
      .querySelectorAll?.('[data-save]')
      .forEach((el) => (el.textContent = saveState))
    const warning = document.getElementById('storageWarning')
    if (warning && warning.remove) warning.remove()
  } catch (e) {
    saveState = 'Chưa lưu'
    document
      .querySelectorAll?.('[data-save]')
      .forEach((el) => (el.textContent = saveState))
    const text =
      (e.name === 'QuotaExceededError'
        ? 'Bộ nhớ trình duyệt đầy.'
        : e.message) + ' Hãy lưu ZIP trước khi tải lại.'
    let warning = document.getElementById('storageWarning')
    if (!warning) {
      warning = document.createElement('div')
      warning.id = 'storageWarning'
      warning.className = 'conflict'
      document.querySelector('main').prepend(warning)
    }
    warning.textContent = text
  }
}
function calendar(k) {
  const v = d.meta[k]?.value
  if (v === undefined) return ''
  const iso = v.split('/').reverse().join('-')
  return (
    '<label>' +
    esc(k) +
    '<input type=date value="' +
    esc(iso) +
    '" onchange="setDay(\'' +
    k +
    '\',this.value)"></label>'
  )
}
function setDay(k, iso) {
  const v = iso.split('-').reverse().join('/')
  const question = d.issues.find((x) =>
    x.question.startsWith('Xác nhận ' + k + ' '),
  )
  if (
    question &&
    question.answer &&
    question.answer !== v &&
    !confirm('Thay ngày đã xác nhận?')
  ) {
    render()
    return
  }
  if (question) {
    question.answer = v
    question.choice = 'Khác'
  }
  d.meta[k] = { value: v, source: 'BA / VH' }
  save()
  render()
}
function edit(o, k, label, long = false, options = null) {
  let i = items.push([o, k]) - 1,
    a = 'oninput="change(' + i + ',this.value)"',
    v = esc(o[k] ?? '')
  return (
    '<label>' +
    esc(label) +
    (options
      ? '<select ' +
        a +
        '>' +
        options
          .map(
            (s) =>
              '<option value="' +
              esc(s) +
              '" ' +
              (s == o[k] ? 'selected' : '') +
              '>' +
              esc(labels[s] || s) +
              '</option>',
          )
          .join('') +
        '</select>'
      : long
        ? '<textarea ' + a + '>' + v + '</textarea>'
        : '<input ' + a + ' value="' + v + '">') +
    '</label>'
  )
}
function change(i, v) {
  let [o, k] = items[i]
  if (
    k === 'mode' &&
    o.status === 'CONFIRMED' &&
    !confirm('Đổi phương án sẽ yêu cầu duyệt lại. Tiếp tục?')
  ) {
    render()
    return
  }
  if (
    k === 'status' &&
    v === 'CONFIRMED' &&
    (!o.approved || o.status === 'NOT_APPLICABLE')
  ) {
    alert('Duyệt trong Cấu hình trước.')
    focusFeature(d.features.indexOf(o))
    return
  }
  o[k] = v
  if (k === 'answer') syncMeta(o)
  if (o.status && k === 'status') {
    document
      .getElementById('f' + d.features.indexOf(o))
      .querySelector('mark').textContent = labels[v] || v
  }
  if (o.status && k != 'status') {
    if (k === 'mode') {
      delete o.compared
      delete o.approved
    }
    if (k === 'name') delete o.approved
    o.status = 'SUGGESTED'
    let node = document.getElementById('f' + d.features.indexOf(o))
    if (node) {
      if (node.querySelector('select'))
        node.querySelector('select').value = o.status
      node.querySelector('mark').textContent = labels[o.status] || o.status
    }
  }
  save()
}
async function post(path, body = JSON.stringify(d), headers = {}) {
  msg.textContent = 'Đang xử lý…'
  try {
    if (['ai','vision'].includes(path)) headers = {...headers,...StudioAI.apiHeaders()}
    let r = await fetch('/' + path, { method: 'POST', body, headers })
    if (!r.ok) throw Error(await r.json())
    msg.textContent = ''
    return r
  } catch (e) {
    msg.textContent = e.message
    if (path !== 'generate') msg.scrollIntoView()
    throw e
  }
}
async function openOrder(el) {
  let f = el.files[0]
  if (!f) return
  msg.textContent = 'Đang mở dự án…'
  const seq = ++opening,
    initial = JSON.stringify(d)
  try {
    let x = /\.zip$/i.test(f.name)
      ? await (await post('unpack', f)).json()
      : f.name.toLowerCase().endsWith('.json')
        ? JSON.parse(await f.text())
        : await (
            await post('parse', f, { File: encodeURIComponent(f.name) })
          ).json()
    if (
      x.schema != '1.0' ||
      !Array.isArray(x.features) ||
      typeof x.meta?.['Tên']?.value !== 'string'
    )
      throw Error('Sai định dạng')
    if (/\.json$/i.test(f.name))
      x = await (await post('prepare', JSON.stringify(x))).json()
    if (seq !== opening || initial !== JSON.stringify(d))
      return alert('Dự án đã đổi, bỏ qua tệp đang mở.')
    if (d && localStorage.order !== savedOrder)
      throw Error(
        'Tab khác đã lưu thay đổi. Hãy xuất ZIP trước khi mở tệp khác.',
      )
    if (d) localStorage.previous = JSON.stringify(d)
    d = x
    selected = 0
    proposal = null
    tab = 0
    save()
    render()
  } catch (e) {
    msg.textContent = e.message
  }
  el.value = ''
}
function matchesFor(f) {
  return lib
    .filter((x) => (x.key && x.key === f.key) || f.matches.includes(x.source))
    .sort((a, b) => Number(b.key === f.key) - Number(a.key === f.key))
}
function reusable(f, x) {
  const accepted = [
    'payment',
    'period',
    'reset',
    'multi',
    'progress',
    'miss',
    'claim',
    'turn',
    'short',
    'stock',
    'exception',
    'social',
    'history',
    'empty',
    'channel',
    'count',
  ]
  if (!x.key || f.key !== x.key) return []
  return f.fields.flatMap((q) => {
    if (q.state || q.value || q.package || !accepted.includes(q.id)) return []
    const v = x.fields?.find((o) => o.id === q.id)
    if (v && ['waiting', 'conflict', 'na'].includes(v.state)) return []
    const answer = v?.value || x.preset?.[q.id]
    return answer && answer !== 'Khác' && q.options.includes(answer)
      ? [[q, answer]]
      : []
  })
}
function previewReuse(i, j) {
  const f = d.features[i],
    x = lib[j]
  if (!active(f)) {
    msg.textContent = 'Hãy khôi phục chức năng trước khi áp dụng mẫu.'
    return
  }
  const texts = {
    actor: x.actor,
    goal: x.goal,
    benefit: x.benefit,
    ac: x.ac.map((a) => a.join(' | ')).join('\n'),
    rules: x.rules.join('\n'),
    ui: x.ui,
  }
  const el = document.createElement('dialog')
  el.style.cssText = 'width:min(720px,95vw);max-height:85vh;overflow:auto'
  el.innerHTML =
    '<h3>' +
    esc(x.source) +
    '</h3><p>Chỉ mục được đánh dấu sẽ áp dụng. Rà soát tên, URL, số liệu, quà và mã tham chiếu trước khi chọn.</p>' +
    reusable(f, x)
      .map(
        ([q, v]) =>
          '<label><input type=checkbox data-field="' +
          esc(q.id) +
          '"> ' +
          esc(q.label + ' — ' + v) +
          '</label>',
      )
      .join('') +
    Object.entries(texts)
      .filter(([k, v]) => v)
      .map(
        ([k, v]) =>
          '<label><input type=checkbox data-text="' +
          k +
          '"> ' +
          {
            actor: 'Vai trò',
            goal: 'Mục tiêu',
            benefit: 'Lợi ích',
            ac: 'Tiêu chí nghiệm thu',
            rules: 'Quy tắc nghiệp vụ',
            ui: 'Đặc tả giao diện',
          }[k] +
          ' • Hiện tại ' +
          esc(f[k] || '—') +
          '<textarea>' +
          esc(v) +
          '</textarea></label>',
      )
      .join('') +
    '<button class=on>Áp dụng phần đã chọn</button><button>Hủy</button>'
  document.body.append(el)
  el.onclose = () => el.remove()
  el.querySelector('button:last-child').onclick = () => el.close()
  el.querySelector('button').onclick = () => {
    const selection = { ids: [], text: {} }
    for (const item of el.querySelectorAll('input:checked')) {
      if (item.dataset.field) selection.ids.push(item.dataset.field)
      else
        selection.text[item.dataset.text] =
          item.parentElement.querySelector('textarea').value
    }
    el.close()
    reuse(i, j, selection)
  }
  el.showModal()
}
function reuse(i, j, selection = null) {
  const x = lib[j],
    f = d.features[i]
  if (!active(f)) {
    msg.textContent = 'Chức năng ngoài phạm vi.'
    return
  }
  if (
    (f.status === 'CONFIRMED' ||
      f.generated ||
      Object.keys(selection?.text || {}).some((k) => f[k])) &&
    !confirm('Áp dụng mẫu sẽ yêu cầu duyệt lại. Tiếp tục?')
  )
    return
  for (const [q, v] of reusable(f, x)) {
    if (!selection?.ids.includes(q.id)) continue
    q.value = v
    q.source = x.source
    q.state = 'template'
  }
  Object.assign(f, selection?.text || {}, {
    reference: x.source,
    status: 'INHERITED',
  })
  save()
  tab = 5
  render()
  let el = document.getElementById('f' + i)
  el.open = true
  el.scrollIntoView()
}
function publish(i) {
  let f = d.features[i]
  const linked = lib.find((t) => t.source === f.reference && t.key === f.key)
  if (
    f.status != 'CONFIRMED' ||
    (!linked &&
      (!(f.rules || f.generated?.rules) || !(f.ac || f.generated?.ac)))
  )
    return alert('Cần xác nhận, AC và BR')
  let custom = JSON.parse(localStorage.custom || '[]')
  let x = {
    ...f,
    source: 'BA · ' + f.name + ' · ' + new Date().toISOString(),
    ac: [f.ac, f.generated?.ac]
      .filter(Boolean)
      .join('\n')
      .split('\n')
      .map((a) => a.split('|')),
    rules: [f.rules, f.generated?.rules].filter(Boolean).join('\n').split('\n'),
    version: custom.filter((t) => t.name == f.name).length + 1,
  }
  if (linked && !f.ac && !f.rules && !f.generated) {
    x.ac = linked.ac
    x.rules = linked.rules
    x.preset = linked.preset || {}
  }
  x = JSON.parse(JSON.stringify(x))
  custom.push(x)
  lib.push(x)
  localStorage.custom = JSON.stringify(custom)
  globalThis.Shared?.schedule()
  alert('Đã lưu mẫu trong trình duyệt')
}
async function add() {
  const before = JSON.stringify(d)
  let next = structuredClone(d)
  next.features.push({
    name: 'Nghiệp vụ mới',
    actor: 'Người dùng',
    source: 'BA',
    mode: 'New',
    status: 'SUGGESTED',
    matches: [],
    goal: '',
    benefit: '',
    rules: '',
    ac: '',
    config: '',
    ui: '',
    key: 0,
  })
  next = await migrate(next)
  if (before !== JSON.stringify(d)) return
  d = next
  selected = d.features.length - 1
  save()
  focusFeature(selected)
}
function library(q = '') {
  document.getElementById('list').innerHTML = lib
    .map((x, j) =>
      contains(x.source, q)
        ? '<details><summary>' +
          esc(x.source) +
          ' · v' +
          esc(x.version) +
          '</summary><pre>' +
          esc(
            x.rules.join('\n\n') +
              '\n\n' +
              x.ac.map((a) => a.join(' • ')).join('\n') +
              (x.ui ? '\n\nGiao diện\n' + x.ui : ''),
          ) +
          '</pre>' +
          (d
            ? '<select id="sel' +
              j +
              '">' +
              d.features
                .map((f) => '<option>' + esc(f.name) + '</option>')
                .join('') +
              '</select> <button onclick="previewReuse(document.getElementById(\'sel' +
              j +
              "').selectedIndex," +
              j +
              ')">Áp dụng mẫu</button>'
            : '') +
          '</details>'
        : '',
    )
    .join('')
}
function render() {
  items = []
  if (tab===7) return Shared.render()
  if (tab !== 1) proposal = null
  msg.textContent = ''
  let tabs = [
    'Order',
    'Cấu hình',
    'Đối chiếu',
    'Xác nhận VH',
    'Xuất tài liệu',
    'Rà soát User Story',
    'Giao diện',
  ]
  if (!d && tab != 2) {
    page.innerHTML =
      '<article id=empty><small>ORDER ANALYZER</small><h1>Từ phiếu order đến User Story</h1><p>Mở file Excel để xem nguồn yêu cầu, đối chiếu nghiệp vụ và soạn tài liệu Word.</p><button class=on onclick="document.querySelector(\'input[type=file]\').click()">Chọn phiếu order</button> <button onclick="sampleOrder()">Thử với mẫu T031</button> <button onclick="sampleOrder(&quot;/server-sample&quot;)">T037 · Server mới</button>' +
      (lib[0]?.version === 'demo'
        ? '<p class=conflict>Hai mẫu chỉ dùng dữ liệu minh họa. Không dùng để xác nhận nghiệp vụ thật.</p>'
        : '') +
      '</article>'
    return
  }
  page.innerHTML = d ? workflow(tabs) : ''
  if (tab === 6) UI.show()
  if (tab === 0) page.innerHTML += orderPage()
  if (tab === 1) page.innerHTML += form()
  if (tab === 5)
    page.innerHTML +=
      '<button onclick="add()">＋ Thêm nghiệp vụ</button>' +
      d.features
        .map(
          (f, i) =>
            '<details id=f' +
            i +
            '><summary>' +
            esc(f.name) +
            ' &nbsp; <mark>' +
            esc(labels[f.status] || f.status) +
            '</mark></summary><small>' +
            esc(f.source) +
            '</small>' +
            review(f) +
            '<button onclick="focusFeature(' +
            i +
            ')">Cấu hình nghiệp vụ</button><h4>Nội dung BA soạn hoặc lấy từ mẫu</h4>' +
            ['name', 'actor', 'goal', 'benefit', 'config', 'ac', 'rules', 'ui']
              .map((k, j) =>
                edit(
                  f,
                  k,
                  [
                    'Tên',
                    'As a',
                    'I want to',
                    'So that',
                    'Cấu hình',
                    'Mỗi dòng một AC • Tình huống | Given… When… Then…',
                    'Mỗi dòng một Business Rule',
                    'Mỗi dòng một trường • Tên | Kiểu | Mô tả | Ghi chú',
                  ][j],
                  j > 3,
                ),
              )
              .join('') +
            edit(f, 'status', 'Duyệt sau khi sửa ', false, [
              'EXTRACTED',
              'INHERITED',
              'SUGGESTED',
              'CONFIRMED',
              'NOT_APPLICABLE',
            ]) +
            '<button onclick="publish(' +
            i +
            ')">Lưu vào thư viện</button></details>',
        )
        .join('')
  if (tab === 2) {
    if (d) page.innerHTML += comparison()
    page.innerHTML +=
       '<button onclick="Shared.open()">Thư viện dùng chung</button><h2>Thư viện nghiệp vụ</h2><input placeholder="Tìm theo tên hoặc mã US" oninput="library(this.value)"><div id=list></div>'
    library()
  }
  if (tab === 3)
    page.innerHTML +=
      queue() +
      d.issues
        .filter((x) => !x.owner)
        .map(generalQuestion)
        .join('') +
      d.tables
        .map(
          (t) =>
            '<details><summary>' +
            esc(t.title) +
            '</summary>' +
            (t.title === 'Mốc VIP'
              ? '<label><input type=checkbox ' +
                (t.ascending ? 'checked' : '') +
                ' onchange="d.tables[' +
                d.tables.indexOf(t) +
                '].ascending=this.checked;save()"> Kiểm tra ngưỡng số tăng dần</label>'
              : '') +
            t.rows
              .map(
                (r) =>
                  '<div class=grid>' +
                  r
                    .map((v, i) =>
                      i
                        ? edit(
                            r,
                            i,
                            ({
                              'Gói nạp': [
                                '',
                                'Mệnh giá',
                                'Giới hạn',
                                'Số lượt',
                              ],
                              'Xác suất': [
                                '',
                                'Quà',
                                'Giới hạn',
                                'Loại',
                                'Tỷ lệ',
                              ],
                              'Mốc VIP': ['', 'Mốc', 'Điều kiện', 'Tên', 'Quà'],
                            }[t.title] || [])[i] || 'Cột ' + i,
                          )
                        : '<small>' + esc(v) + '</small>',
                    )
                    .join('') +
                  '</div>',
              )
              .join('') +
            '</details>',
        )
        .join('')
  if (tab === 4)
    page.innerHTML +=
      '<article>' +
      edit(d, 'reviewer', 'Người duyệt') +
      '<br><div class=row><button onclick="checkProject()">Kiểm tra trước khi xuất</button><button onclick="download(\'json\')">Lưu JSON (không kèm ảnh)</button><button onclick="UI.zip()">Lưu ZIP kèm ảnh</button><button onclick="download(\'draft\')">Word nháp</button><button class=on onclick="download(\'final\')">Word chính thức</button></div></article>' +
      d.features
        .filter((f) => f.status != 'NOT_APPLICABLE')
        .map(
          (f, i) =>
            '<article><h3>US_' +
            String(i + 1).padStart(3, '0') +
            ' · ' +
            esc(f.name) +
            '</h3><pre>' +
            esc(
              [f.actor, f.goal, f.benefit, f.config, f.ac, f.rules, f.ui].join(
                '\n\n',
              ),
            ) +
            '</pre>' +
            review(f) +
            '</article>',
        )
        .join('')
}
async function restore() {
  if (!localStorage.previous) {
    msg.textContent = 'Chưa có bản trước.'
    return
  }
  if (!confirm('Khôi phục toàn bộ dự án trước?')) return
  const before = JSON.stringify(d)
  try {
    const x = await migrate(JSON.parse(localStorage.previous))
    if (before !== JSON.stringify(d)) return
    localStorage.previous = before
    d = x
    selected = 0
    proposal = null
    save()
    render()
  } catch (e) {
    msg.textContent = e.message
  }
}
let analyzing = false
async function ai() {
  if (!StudioAI.paid()) return StudioAI.run('work')
  if (analyzing) return
  if (
    confirm(
      'Gửi văn bản Excel, quyết định, giao diện đã xác nhận và trích đoạn thư viện liên quan đến OpenAI để bổ sung đề xuất? Có thể tính phí API.',
    )
  ) {
    analyzing = true
    try {
      const before = JSON.stringify(d),
        res = await (await post('ai', before)).json()
      if (JSON.stringify(d) !== before)
        return alert('Dữ liệu đã đổi. Hãy phân tích lại.')
      d = res
      save()
      focusFeature(0)
      msg.textContent = d.aiUsage?.cached
        ? 'Đã dùng lại phân tích AI.'
        : 'AI đề xuất • Cần BA duyệt. Token vào / ra ' +
          (d.aiUsage?.input ?? '—') +
          ' / ' +
          (d.aiUsage?.output ?? '—')
    } catch (e) {
      msg.textContent = e.message
    } finally {
      analyzing = false
    }
  }
}
async function checkProject() {
  const { blockers: errors, warnings } = await (await post('review')).json()
  msg.textContent =
    (errors.length
      ? 'BLOCKER • ' + errors.join('\nBLOCKER • ')
      : 'INFO • Đã qua kiểm tra cấu hình. BA cần rà soát nội dung trước khi phát hành.') +
    warnings.map((x) => '\nWARNING • ' + x).join('')
  msg.scrollIntoView()
}
let exporting = false
async function download(k) {
  if (exporting) return
  exporting = true
  try {
    let a = document.createElement('a')
    a.href = URL.createObjectURL(
      k == 'json'
        ? new Blob([JSON.stringify(d, null, 2)])
        : await (await post(k)).blob(),
    )
    a.download = 'BA-' + k + (k == 'json' ? '.json' : '.docx')
    a.click()
    setTimeout(() => URL.revokeObjectURL(a.href), 5000)
    msg.textContent = 'Đã tạo tệp ' + a.download
  } catch (e) {
    msg.textContent = e.message
  } finally {
    exporting = false
  }
}
fetch('/logic')
  .then((r) => r.json())
  .then(async (x) => {
    if (globalThis.Shared) await Shared.start()
    if (d) d = await migrate(d)
    lib = x.concat(JSON.parse(localStorage.custom || '[]'))
    render()
  })
  .catch((e) => {
    msg.textContent = 'Không mở được dữ liệu đã lưu • ' + e.message
  })
