"""Prevent accidental publication of local material. Run before committing and in CI."""
from pathlib import Path
import subprocess
import sys
from release import SECRET, ASSETS

ROOT=Path(__file__).resolve().parents[1]
PUBLIC={'.gitattributes','.gitignore','README.md','build.py','requirements-dev.txt',
        '.github/workflows/pages.yml','.github/workflows/links.yml','.githooks/pre-commit'}
PUBLIC.update('assets/'+name for name in ASSETS)
PUBLIC.update('data/'+name for name in ('opening.html','portfolio.json','site.json','projects.json',
              'datasets.json','publications.json','resources.json','software.json','working-papers.json'))

PUBLIC.update(('data/templates/art_students.html','data/templates/art_services.html','data/templates/art_collaborate.html','data/audiences.json','data/templates/audience.html','screens/home.webp','screens/sonar.webp','data/labels.json'))
PUBLIC.update('data/templates/'+name+'.html' for name in (
    'accessibility',
    'article',
    'contact',
    'dataset_details',
    'home',
    'home_film',
    'lab_page',
    'legacy_redirects',
    'not_found',
    'privacy',
    'profile',
    'project_sheet',
    'projects_page',
    'publication_page',
    'resource_cards',
    'shell',
    'teaching',
    'teaching_2',
    'work_card',
    'working_paper',
))

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)

def main():
    files=git('ls-files','-z').decode().strip(chr(0)).split(chr(0))
    with subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as reader:
        return inspect(files,reader)

def inspect(files,reader):
    for name in files:
        p=Path(name)
        if name not in PUBLIC and not (len(p.parts)==2 and p.parts[0] in ('tools','tests') and p.suffix=='.py'):
            sys.exit('File outside public inventory. Check the index locally.')
        if p.suffix not in ('.avif','.webp','.jpg','.woff2','.mp4','.pdf'):
            reader.stdin.write((':'+name+'\n').encode())
            reader.stdin.flush()
            _,kind,size=reader.stdout.readline().split()
            if kind!=b'blob':
                sys.exit('Only regular files are supported.')
            data=reader.stdout.read(int(size)).decode('utf8')
            reader.stdout.read(1)
            if SECRET.search(data):
                sys.exit('Possible private path or credential. Check staged files locally.')
    print('Public inventory checked:',len(files),'files')

if __name__=='__main__':main()
