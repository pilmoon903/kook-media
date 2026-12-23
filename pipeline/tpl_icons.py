def icon(name,size=56,color="#141414"):
    s=f'width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    d={'up':'<path d="M12 19V5M5 12l7-7 7 7"/>','eq':'<path d="M5 9h14M5 15h14"/>','down':'<path d="M12 5v14M5 12l7 7 7-7"/>',
    'all':'<circle cx="8" cy="7" r="3"/><circle cx="16" cy="7" r="3"/><path d="M3 20c0-3 2-6 5-6s5 3 5 6M11 20c0-3 2-6 5-6s5 3 5 6"/>',
    'home':'<path d="M3 11l9-7 9 7v9H3z"/><path d="M10 20v-5h4v5"/>',
    'friend':'<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6"/><path d="M16 4.5a3 3 0 010 7M18 14c2 .8 3 3 3 6"/>',
    'boss':'<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13h18"/>',
    'stranger':'<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 114 2c-1 .6-1.5 1.2-1.5 2.5M12 17h.01"/>'}[name]
    return f'<svg {s}>{d}</svg>'
KEYS=[('AGE',[('up','OLDER','Older'),('eq','SAME','Same'),('down','YOUNGER','Younger')]),
      ('GENDER',[('all','ANYONE','Anyone')]),
      ('WHO',[('home','FAMILY','Family'),('friend','FRIEND','Friends'),('boss','BOSS','Boss'),('stranger','STRANGER','Stranger')])]

