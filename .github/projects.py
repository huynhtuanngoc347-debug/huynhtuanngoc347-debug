import json, os, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

names = {
    'QuanLyCongViecTaiKhoaCNTT': ('Quản lý công việc khoa CNTT', 'React · NestJS · SQL Server'),
    'Pet_shop': ('Happy Pet Shop', 'React · Spring Boot'),
    'Spam_Email': ('Nhận diện email rác', 'Python'),
    'Comment_classification': ('Phân loại bình luận', 'Python')
}
def projects(owner):
    page = 1
    while True:
        url = f'https://api.github.com/users/{owner}/repos?type=owner&sort=pushed&direction=desc&per_page=100&page={page}'
        headers = {'User-Agent':'profile-readme'}
        if os.getenv('GH_TOKEN'):
            headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
        with urlopen(Request(url,headers=headers),timeout=30) as response:
            batch = json.load(response)
        yield from batch
        if len(batch)<100:
            break
        page += 1

def render(owner, repos):
    rows = []
    for r in sorted(repos,key=lambda r:r.get('pushed_at') or '',reverse=True):
        name = r['name']
        if name.lower()==owner.lower() or any(r.get(k) for k in ('private','fork','archived','disabled')) or r.get('visibility','public')!='public':
            continue
        title, stack = names.get(name,(re.sub('[_-]+',' ',name).strip() or name,r.get('language')))
        link = f'https://github.com/{owner}/{quote(name,safe="")}'
        rows.append(f'**[{title}]({link})**' + ('　'+f'`{stack}`' if stack else ''))
        if len(rows)==6:
            break
    return '\n\n'.join(rows)

if __name__=='__main__':
    owner = os.getenv('GITHUB_REPOSITORY_OWNER','huynhtuanngoc347-debug')
    file = Path('README.md')
    before, tail = file.read_text(encoding='utf8').split('<!-- projects:start -->')
    _, after = tail.split('<!-- projects:end -->')
    body = render(owner, projects(owner))
    if not body:
        raise SystemExit('No projects found. README unchanged.')
    file.write_text(before+'<!-- projects:start -->\n\n'+body+'\n\n<!-- projects:end -->'+after,encoding='utf8')
