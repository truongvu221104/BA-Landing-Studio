from backend.configuration import active,answer
from backend.validation import problems,snapshot

def generate(f):
    errors=problems(f)
    if errors:raise ValueError('\n'.join(errors))
    name=f['name']
    rules=[]; criteria=[]; ui=[]; conditions=[]
    claim=next((answer(q) for q in active(f) if q['id']=='claim' and q['state']!='na'),'')
    for q in active(f):
        if q['state']=='na': continue
        v=answer(q).replace('\n',' ').replace('|','/')
        label=q['label'].rstrip('?').replace('|','/')
        rule=label+' — '+v
        rules.append(rule)
        if q['group']=='Điều kiện':conditions.append(rule)
        if 'package' in q:
            package=label.split(' ·')[0]
            if claim=='Người chơi bấm nhận':
                ac=f'Given giao dịch {package} đã được ghi nhận và người chơi đủ điều kiện When người chơi bấm nhận Then cộng {v} lượt'
            elif claim=='Tự động cộng':
                ac=f'Given người chơi đủ điều kiện When giao dịch {package} được ghi nhận Then tự động cộng {v} lượt'
            else:
                ac=f'Given người chơi đủ điều kiện When giao dịch {package} được ghi nhận Then số lượt theo gói là {v} lượt'
        elif q['id']=='days':
            ac=f'Given người chơi đang tham gia {name} When tiến độ đạt {v} ngày Then đạt điều kiện số ngày của {name}'
        elif q['id']=='level':
            ac=f'Given người chơi tham gia {name} When cấp độ thấp hơn {v} Then chưa đạt điều kiện cấp độ tối thiểu'
        elif q['id']=='claim' and v=='Người chơi bấm nhận':
            ac=f'Given người chơi đạt điều kiện {name} When người chơi bấm nhận Then hệ thống thực hiện trao thưởng theo cấu hình đã chốt'
        elif q['group']=='Ngoại lệ':
            ac=f'Given người chơi đang thực hiện {name} When xảy ra trường hợp “{label}” Then {v}'
        elif q['group']=='Điều kiện':
            ac=f'Given người chơi yêu cầu thực hiện {name} When kiểm tra điều kiện Then áp dụng quy tắc “{rule}”'
        else:
            ac=f'Given người chơi đủ điều kiện When thực hiện {name} Then hệ thống áp dụng “{rule}”'
        criteria.append(label+' | '+ac)
        if v=='Khóa thao tác':ui.append(name+' | Nút | Vô hiệu hóa khi không đủ điều kiện | '+label)
        if v=='Người chơi bấm nhận':ui.append('Nhận thưởng | Nút | Người chơi chủ động nhận quà | '+name)
        if v=='Hiển thị thông báo':ui.append('Thông báo | Thông báo | '+label+' | Nội dung cần BA kiểm tra')
    if f.get('vh','').strip():rules.append('Quy định riêng của VH — '+f['vh'].strip().replace('\n',' '))
    if not criteria:raise ValueError('Cần ít nhất một quy tắc áp dụng cho nghiệp vụ.')
    return dict(sourceIds=[q['id'] for q in active(f) if q['state']!='na'],rules='\n'.join(rules),ac='\n'.join(criteria),ui='\n'.join(ui),
                goal=name,benefit='Thực hiện '+name+' theo thể lệ sự kiện',
                flow=' → '.join(['Người chơi chọn '+name]+(['Kiểm tra '+', '.join(conditions)] if conditions else [])+['Thực hiện theo các quy tắc đã duyệt']),approved=snapshot(f))

def combined(f,k):
    return '\n'.join(filter(None,[f.get(k,''),f.get('generated',{}).get(k,'')]))
