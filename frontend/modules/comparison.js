const modes = ['Reuse', 'Configure', 'Modify', 'New']
function featureSource(f) {
  return f.source === 'BA'
    ? 'BA bổ sung'
    : /^S\d+!/.test(f.source)
      ? 'Excel'
      : /AI/i.test(f.source)
        ? 'AI đề xuất'
        : 'Tham chiếu'
}
function featureFilter() {
  const values = [
    'Tất cả',
    'Chưa xử lý',
    'Đã xác nhận',
    'Cần xác nhận VH',
    'Có mâu thuẫn',
    'Ngoài phạm vi',
    'Excel',
    'BA bổ sung',
    'AI đề xuất',
    'Tham chiếu',
    ...modes,
  ]
  return (
    '<input type=search placeholder="Tìm chức năng…" aria-label="Tìm chức năng" value="' +
    esc(view.search) +
    '" oninput="remember({search:this.value});filterFeatures()"><select aria-label="Lọc chức năng" onchange="remember({filter:this.value});filterFeatures()">' +
    values
      .map(
        (v) =>
          '<option value="' +
          v +
          '" ' +
          (view.filter === v ? 'selected' : '') +
          '>' +
          (labels[v] || v) +
          '</option>',
      )
      .join('') +
    '</select>'
  )
}
function filtered(g) {
  const v = view.filter
  return d.features
    .map((f, i) => i)
    .filter((i) => {
      const f = d.features[i]
      if (
        !contains(
          [f.name, f.config, f.orderExcerpt, f.source, f.group].join(' '),
          view.search,
        )
      )
        return false
      if (!v || v === 'Tất cả') return true
      if (!active(f)) return v === 'Ngoài phạm vi'
      return (
        v === featureSource(f) ||
        v === f.mode ||
        (v === 'Chưa xử lý' &&
          !f.reference &&
          !f.compared &&
          f.status !== 'CONFIRMED') ||
        (v === 'Đã xác nhận' && f.status === 'CONFIRMED') ||
        (g[v === 'Cần xác nhận VH' ? 1 : 3].some((x) => x.i === i) &&
          (v === 'Cần xác nhận VH' || v === 'Có mâu thuẫn'))
      )
    })
}
function filterFeatures() {
  const ids = filtered(classify())
  for (const el of document.querySelectorAll('[data-feature]'))
    el.hidden = !ids.includes(+el.dataset.feature)
}
function featureTable(issues) {
  const ids = filtered(classify())
  return (
    '<article><div class=row><h3 class=push>Danh sách chức năng</h3><button class=on onclick="manualFeature()">Thêm chức năng</button></div>' +
    featureFilter() +
    '<div class=scroll><table class=sheet><thead><tr>' +
    [
      'STT',
      'Tên chức năng',
      'Nhóm',
      'Nguồn',
      'Phương án',
      'Trạng thái',
      'Vấn đề',
      'Thao tác',
    ]
      .map((x) => '<th>' + x + '</th>')
      .join('') +
    '</tr></thead><tbody>' +
    d.features
      .map(
        (f, i) =>
          '<tr data-feature=' +
          i +
          ' ' +
          (ids.includes(i) ? '' : 'hidden') +
          '><td>' +
          (i + 1) +
          '</td><td><button onclick="featureDetail(' +
          i +
          ')">' +
          esc(f.name) +
          '</button></td><td>' +
          esc(f.group || f.name) +
          '</td><td>' +
          featureSource(f) +
          ' ' +
          sourceLink(f.source) +
          '</td><td>' +
          esc(labels[f.mode]) +
          '</td><td>' +
          esc(labels[f.status]) +
          '</td><td>' +
          issues.filter((x) => x.i === i).length +
          '</td><td>' +
          scopeButton(i) +
          '</td></tr>',
      )
      .join('') +
    '</tbody></table></div></article>'
  )
}
function scopeButton(i) {
  return (
    "<button onclick=\"this.closest('dialog')?.close();selected=" +
    i +
    ';toggleScope()">' +
    (active(d.features[i]) ? 'Ngoài phạm vi' : 'Khôi phục') +
    '</button>'
  )
}
function featureDetail(i) {
  const f = d.features[i]
  const box = modal(
    '<h3>' +
      esc(f.name) +
      '</h3><p>' +
      esc(f.orderExcerpt || f.config) +
      '</p><small>' +
      esc(
        [f.source, f.note, labels[f.mode], labels[f.status]]
          .filter(Boolean)
          .join(' • '),
      ) +
      '</small><p>' +
      esc(
        matchesFor(f)
          .map((x) => x.source)
          .join(', '),
      ) +
      '</p><pre>' +
      esc(
        classify()
          .flat()
          .filter((x) => x.i === i)
          .map((x) => x.text)
          .join('\n'),
      ) +
      '</pre><details><summary>Lịch sử quyết định</summary>' +
      esc(
        d.decisions
          .filter((x) => x.uid === f.uid)
          .map((x) => x.at + ' • ' + x.field + ' • ' + JSON.stringify(x.before))
          .join('\n'),
      ) +
      '</details><div class=row>' +
      sourceLink(f.source) +
      '<button onclick="compareAt(' +
      i +
      ')">Đối chiếu</button><button onclick="focusFeature(' +
      i +
      ')">Cấu hình</button><button onclick="tab=5;render();document.querySelector(\'#f' +
      i +
      '\').open=true">Chỉnh sửa</button>' +
      scopeButton(i) +
      '</div>',
  )
  for (const b of box.querySelectorAll('.row button'))
    (b.type = 'button'), b.addEventListener('click', () => box.close())
}
function manualFeature() {
  modal(
    '<h3>Thêm chức năng</h3>' +
      ['Tên chức năng', 'Nhóm nghiệp vụ', 'Mô tả', 'Ghi chú nguồn']
        .map(
          (k, i) =>
            '<label>' +
            k +
            '<input name=x' +
            i +
            ' ' +
            (i ? '' : 'required') +
            '></label>',
        )
        .join('') +
      '<label>Phương án<select name=mode>' +
      [...modes]
        .reverse()
        .map((v) => '<option value="' + v + '">' + labels[v] + '</option>')
        .join('') +
      '</select></label>',
    async (data) => {
      const name = data.get('x0').trim()
      if (!name) throw Error('Hãy nhập tên chức năng')
      const before = JSON.stringify(d),
        next = structuredClone(d)
      next.features.push({
        name,
        group: data.get('x1'),
        config: data.get('x2'),
        orderExcerpt: data.get('x2'),
        note: data.get('x3'),
        actor: 'Người dùng',
        source: 'BA',
        mode: data.get('mode'),
        status: 'SUGGESTED',
        matches: [],
        goal: '',
        benefit: '',
        rules: '',
        ac: '',
        ui: '',
        key: 0,
      })
      const updated = await migrate(next)
      if (before !== JSON.stringify(d)) throw Error('Dự án đã thay đổi')
      d = updated
      remember({ search: '', filter: 'Tất cả', uid: d.features.at(-1).uid })
      save()
      render()
    },
  )
}
function compareAt(i) {
  if (!d.features[i]) return
  remember({ uid: d.features[i].uid })
  tab = 2
  render()
  document.querySelector('.rail .on')?.scrollIntoView({ block: 'nearest' })
}
function advance(i, step, commit = false) {
  if (commit) {
    d.features[i].compared = true
    save()
  }
  const ids = filtered(classify()),
    j = ids.indexOf(i)
  const next = step
    ? j === -1
      ? ids.find((k) => k > i)
      : ids[j + step]
    : ids.find(
        (k) =>
          k !== i &&
          active(d.features[k]) &&
          !d.features[k].compared &&
          !d.features[k].reference &&
          d.features[k].status !== 'CONFIRMED',
      )
  if (next == null) {
    render()
    msg.textContent = 'Không còn chức năng phù hợp.'
  } else compareAt(next)
}
function comparison() {
  const fs = d.features,
    ids = filtered(classify())
  if (!fs.length) return '<article>Chưa có chức năng.</article>'
  const i = Math.max(
      0,
      fs.findIndex((f) => f.uid === view.uid),
    ),
    f = fs[i]
  const rail =
    '<aside class=rail><b>' +
    fs.filter(
      (x) =>
        x.compared || x.reference || !active(x) || x.status === 'CONFIRMED',
    ).length +
    ' / ' +
    fs.length +
    ' đã xử lý</b>' +
    featureFilter() +
    fs
      .map(
        (x, k) =>
          '<button data-feature=' +
          k +
          ' ' +
          (ids.includes(k) ? '' : 'hidden') +
          ' class="' +
          (k === i ? 'on' : '') +
          '" onclick="compareAt(' +
          k +
          ')">' +
          esc(x.name) +
          '<small>' +
          esc(labels[x.status]) +
          '</small></button>',
      )
      .join('') +
    '</aside>'
  const refs = matchesFor(f)
    .map((x) => {
      const j = lib.indexOf(x)
      return (
        '<article><b>' +
        esc(x.source) +
        '</b><small>' +
        (x.key === f.key ? 'Cùng chức năng' : 'Gần về nội dung') +
        ' • ' +
        x.ac.length +
        ' AC • ' +
        x.rules.length +
        ' BR ' +
        (x.source === f.reference ? ' • Đã chọn' : '') +
        '</small><p>' +
        esc(x.goal) +
        '</p>' +
        (active(f)
          ? '<button onclick="reuse(' +
            i +
            ',' +
            j +
            ')">Liên kết mẫu</button> <button onclick="previewReuse(' +
            i +
            ',' +
            j +
            ')">Chọn và sửa trước</button>'
          : '') +
        '</article>'
      )
    })
    .join('')
  return (
    '<div class=workspace>' +
    rail +
    '<div class=panel><h2>' +
    esc(f.name) +
    '</h2>' +
    (active(f)
      ? edit(f, 'mode', 'Phương án ', false, modes)
      : '<mark>Ngoài phạm vi</mark>') +
    '<p>' +
    esc(f.orderExcerpt || f.config) +
    '</p>' +
    sourceLink(f.source) +
    '<h3>Mẫu tham chiếu</h3>' +
    (refs || '<p>Không có mẫu phù hợp.</p>') +
    '<details><summary>Nội dung hiện tại</summary><pre>' +
    esc(
      [f.reference, f.actor, f.goal, f.benefit, f.ac, f.rules, f.ui].join('\n'),
    ) +
    '</pre></details><div class="row bar"><button onclick="advance(' +
    i +
    ',-1)">Trước</button><button onclick="advance(' +
    i +
    ',1)">Tiếp theo</button><button onclick="advance(' +
    i +
    ',0)">Chưa xử lý tiếp theo</button>' +
    scopeButton(i) +
    '<button onclick="advance(' +
    i +
    ',1)">Bỏ qua</button><button class=on onclick="advance(' +
    i +
    ',1,true)">Lưu và tiếp tục</button></div></div></div>'
  )
}
