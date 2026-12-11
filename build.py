# -*- coding: utf-8 -*-
"""把小程序真实 WXML / WXSS 转换为网页可用的模板与样式。

- WXSS: rpx -> px（750rpx = 390px，即 iPhone 屏宽），page 选择器 -> :root
- WXML: 保留 view/text/block 等标签与全部 class，仅做 HTML 兼容替换
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, '..', 'comic-photo-miniapp')
OUT = ROOT

RPX = 0.52  # 390 / 750


def convert_css(text):
    text = re.sub(r'(\d+(?:\.\d+)?)rpx', lambda m: ('%.2f' % (float(m.group(1)) * RPX)).rstrip('0').rstrip('.') + 'px', text)
    text = re.sub(r'\bpage\s*\{', ':root {', text, count=1)
    return text


def convert_wxml(text):
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'<image\b', '<img', text)
    text = re.sub(r'<scroll-view\b', '<div', text)
    text = re.sub(r'</scroll-view>', '</div>', text)
    text = re.sub(r'<picker\b', '<div data-picker="1" bindtap="onDatePick"', text)
    text = re.sub(r'</picker>', '</div>', text)
    text = re.sub(r'<block\b', '<div class="wx-block"', text)
    text = re.sub(r'</block>', '</div>', text)
    text = re.sub(r'<canvas\b', '<canvas', text)
    # 自闭合 textarea -> 成对
    text = re.sub(r'<textarea([^>]*?)/>', r'<textarea\1></textarea>', text)
    # 去掉小程序专用属性
    text = re.sub(r'\s(?:wx:key|open-type|adjust-position|placeholder-class|mode)="[^"]*"', '', text)
    text = re.sub(r'\sfocus(?=[\s/>])', ' ', text)
    text = re.sub(r'\sscroll-[xy](?=[\s/>])', ' ', text)
    return text


def main():
    wxml = open(os.path.join(SRC, 'pages', 'app', 'app.wxml'), encoding='utf-8').read()
    css = open(os.path.join(SRC, 'app.wxss'), encoding='utf-8').read()
    page_css_path = os.path.join(SRC, 'pages', 'app', 'app.wxss')
    if os.path.exists(page_css_path):
        css += '\n' + open(page_css_path, encoding='utf-8').read()

    with open(os.path.join(OUT, 'template.js'), 'w', encoding='utf-8') as f:
        f.write('// 由 build.py 自动生成，请勿手改\n')
        f.write('window.__WXML__ = ' + json.dumps(convert_wxml(wxml), ensure_ascii=False) + ';\n')

    with open(os.path.join(OUT, 'wxss.css'), 'w', encoding='utf-8') as f:
        f.write('/* 由 build.py 自动生成：app.wxss 原样转换（rpx -> px） */\n')
        f.write(convert_css(css))

    print('template.js / wxss.css 已生成')


if __name__ == '__main__':
    main()
