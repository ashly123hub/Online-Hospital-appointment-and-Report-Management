import os
import re

base_dir = r'd:\2026\HealthStack-System-main (3) (1)\HealthStack-System-main\HealthStack-System-main'
static_dir = os.path.join(base_dir, 'static')
templates_dir = os.path.join(base_dir, 'templates') 
css_dir = os.path.join(static_dir, 'HealthStack-System', 'css')

html_files = []
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.html') or f.endswith('.css'):
            html_files.append(os.path.join(root, f))

missing_images = set()

img_pattern1 = re.compile(r'"([^"]+\.(?:png|jpg|jpeg|gif|svg))"', re.IGNORECASE)
img_pattern2 = re.compile(r"'([^']+\.(?:png|jpg|jpeg|gif|svg))'", re.IGNORECASE)
url_pattern = re.compile(r'url\((?:["\']?)(.+?(?:\.png|\.jpg|\.jpeg|\.gif|\.svg))(?:["\']?)\)', re.IGNORECASE)

for file in html_files:
    try:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
            paths = img_pattern1.findall(content) + img_pattern2.findall(content) + url_pattern.findall(content)
            for path in paths:
                full_path = ""
                # resolve path
                if 'static/' in path:
                    rel_path = path.split('static/')[-1]
                    full_path = os.path.join(static_dir, rel_path.replace('/', '\\'))
                elif path.startswith('../images/'):
                    if file.endswith('.css'):
                        file_dir = os.path.dirname(file)
                        full_path = os.path.normpath(os.path.join(file_dir, path.replace('/', '\\')))
                elif 'HealthStack-System/images/' in path:
                    rel_path = path.split('HealthStack-System/')[-1]
                    full_path = os.path.join(static_dir, 'HealthStack-System', rel_path.replace('/', '\\'))
                else:
                    # try resolving relative to HealthStack-System
                    if path.startswith('assets/'):
                        full_path = os.path.join(static_dir, 'HealthStack-System', path.replace('/', '\\'))
                
                if full_path:
                    full_path = full_path.split('?')[0] # remove get arguments
                    if not os.path.exists(full_path):
                        missing_images.add((file.replace(base_dir, ''), path, full_path.replace(base_dir, '')))
    except Exception as e:
        pass

if not missing_images:
    print('No missing images found based on simple patterns.')
else:
    print('Missing Images:')
    for file, path, full_path in missing_images:
        print(f'File: {file} \n -> Code Path: {path} \n -> Expected File: {full_path}')
