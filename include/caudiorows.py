"""Compact controls drawn inside the existing Sound tab."""
import pygame


def row(ui, index, count, selected, title, display, number, is_output, key=None):
    width, height = ui.res['x'], ui.res['y']
    top = ui.footer_rect('tab1')[1] + ui.tab_height() + height//40
    gap = max(3, height//90)
    pitch = (ui.footer_rect('escape')[1] - height//25 - top)//(count+1)
    rect = pygame.Rect(width//16, top+(index-1)*pitch, width*7//8, pitch-gap)
    active = index == selected
    cyan = (119, 239, 242)
    radius = max(4, rect.h//8)
    pygame.draw.rect(ui.screen, (48, 74, 99) if not active else (26, 66, 87), rect, border_radius=radius)
    if active:
        pygame.draw.rect(ui.screen, cyan, rect, max(2, height//250), border_radius=radius)
    def text(label, x, w, align='Center'):
        box = pygame.Rect(rect.x+x*rect.w, rect.y+rect.h*.13, w*rect.w, rect.h*.74)
        ui.blit_text2(str(label), box, color=(249,252,255), align=align, divider=1.55)
    text(title,.018,.382,'Left')
    if is_output:
        field = pygame.Rect(rect.x+.42*rect.w,rect.y+rect.h*.13,.56*rect.w,.74*rect.h)
        pygame.draw.rect(ui.screen,(18,38,61),field,border_radius=radius)
        pygame.draw.rect(ui.screen,cyan,field,2,border_radius=radius)
        text(display,.437,.46,'Left')
        x,y = field.right-rect.w//38,field.centery
        d=max(4,rect.h//8)
        pygame.draw.polygon(ui.screen,cyan,[(x-d,y-d//2),(x+d,y-d//2),(x,y+d//2)])
    else:
        pos = max(0,min(100,int(float(number))))
        if (key or title) == 'mix_balance':
            text(f'{100-pos} %',.408,.09)
            start=.51
        else:
            start=.43
        text(f'{pos} %',.89,.1)
        x,y,end = rect.x+int(rect.w*start),rect.centery,rect.x+int(.87*rect.w)
        at=x+round((end-x)*pos/100)
        pygame.draw.line(ui.screen,(130,165,190),(x,y),(end,y),max(3,rect.h//9))
        pygame.draw.line(ui.screen,cyan,(x,y),(at,y),max(3,rect.h//9))
        pygame.draw.circle(ui.screen,cyan,(at,y),max(6,rect.h//6))
    return tuple(rect)
