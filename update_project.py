from pathlib import Path
import re, json, zipfile, shutil, html

ROOT=Path('/mnt/data/metal_perm59_build')

# Product photo references found in public product catalog pages. These remain demo illustrations,
# not photos of the user's own stock. Each gallery has three square images and source-page links.
GALLERIES = {
'rebar': [
 {'src':'https://ko-met.ru/assets/images/catalog/armatura-a500s.jpg','alt':'Пучки рифлёной арматуры А500С','source':'https://ko-met.ru/armatura-stalnaya/armatura-a500s','label':'Пачка арматуры'},
 {'src':'https://esvai.ru/thumb/2/pSeRKm281JMZnK4api8kag/750r750/d/armatura_riflenaya.jpg','alt':'Арматурные стержни А500С на складе','source':'https://esvai.ru/magazin/product/armatura-22-a3-a500s-dl-11-7m','label':'Складской прокат'},
 {'src':'https://sever-derevo.ru/image/cache/catalog/images/products/armatura-1_guetzli-800x650.jpg','alt':'Крупный план рифлёной арматуры','source':'https://sever-derevo.ru/armatura-a500s-21mm/','label':'Профиль стержня'},
],
'tube': [
 {'src':'https://image.makewebcdn.com/makeweb/m_1200x600/oEyAfoka5/DefaultData/blog_3.jpeg','alt':'Пачки квадратных и прямоугольных профильных труб','source':'https://www.thaihardwaresolution.com/content/6902/blog-%E0%B9%80%E0%B8%AB%E0%B8%A5%E0%B9%87%E0%B8%81%E0%B8%81%E0%B8%A5%E0%B9%88%E0%B8%AD%E0%B8%87%E0%B9%81%E0%B8%9A%E0%B8%99-vs-%E0%B9%80%E0%B8%AB%E0%B8%A5%E0%B9%87%E0%B8%81%E0%B8%81%E0%B8%A5%E0%B9%88%E0%B8%AD%E0%B8%87%E0%B8%AA%E0%B8%B5%E0%B9%88%E0%B9%80%E0%B8%AB%E0%B8%A5%E0%B8%B5%E0%B9%88%E0%B8%A2%E0%B8%A1','label':'Сечение трубы'},
 {'src':'https://marketstal.pl/userdata/public/gfx/7891/profil-stalowy-30x20-1.jpg','alt':'Прямоугольная профильная труба в связках','source':'https://marketstal.pl/Profil-stalowy-zamkniety-30x20x1%2C5x6000','label':'Партия профиля'},
 {'src':'https://metallcentr78.ru/d/prof_truba.jpg','alt':'Пачка прямоугольной профильной трубы','source':'https://metallcentr78.ru/truba-profilnaya-so-sklada-v-sankt-peterburge','label':'Труба на складе'},
],
'channel': [
 {'src':'https://stalnoydom.ru/upload/iblock/f27/shvll_st3sp_001.jpg','alt':'Горячекатаный стальной швеллер П-образного сечения','source':'https://stalnoydom.ru/catalog/shveller_30_10103/','label':'Горячекатаный швеллер'},
 {'src':'https://mirostal.ru/upload/iblock/b2b/1bmnfn0pd6sn4vy75loiz84mfqqn5xa8.jpg','alt':'Пачки стального швеллера на складе','source':'https://mirostal.ru/product/shveller-33e/','label':'Складская партия'},
 {'src':'https://steelradar.ru/upload/resize_cache/uf/cc2/1000_1000_1/3.jpg','alt':'Стальные швеллеры с видимым П-образным сечением','source':'https://steelradar.ru/catalog/shveller/shveller-16p/','label':'Профиль швеллера'},
],
'angle': [
 {'src':'https://stalgroup.ru/thumb/2/AO-ePkYWesdirca0SaKIjw/r/d/ugoltovar-min.jpg','alt':'Горячекатаный стальной равнополочный уголок','source':'https://stalgroup.ru/magazin/product/ugolok-metallicheskij-40-h-40-h-4-mm','label':'Равнополочный уголок'},
 {'src':'https://evraz.market/upload/uf/147/1v4784czcmxaaacv9vxckdg95ncou533/9XfVx9.webp','alt':'Пачки горячекатаного стального уголка','source':'https://evraz.market/metalloprokat/fasonnyy_prokat/ugolok/ugolok_goryachekatanyy_50kh5_s255_gost_27772_2021_12000/','label':'Прокат в пачках'},
 {'src':'https://pavlodar.kzmc.kz/media/uploads/images/sudovoj_ugolok.jpg','alt':'Стальные уголковые профили на складе','source':'https://pavlodar.kzmc.kz/katalog__fasonnyj_prokat_ugolok/','label':'Уголковый профиль'},
]
}

# ---- INDUSTRIAL MAIN ----
p=ROOT/'index.html'
s=p.read_text(encoding='utf-8')

# Contact ribbon inside sticky header. House number, business hours and MAX URL are deliberately not invented.
old='<header class="site-header"><div class="header-inner">'
new='''<header class="site-header">
<div class="contact-ribbon"><div class="contact-ribbon-inner">
  <a class="contact-item contact-address" href="https://yandex.ru/maps/?text=улица%20Героев%20Хасана%2C%20Пермь" target="_blank" rel="noopener">
    <span class="contact-icon" aria-hidden="true">⌖</span><span><strong>г. Пермь, ул. Героев Хасана</strong><small>Адрес склада · номер дома добавим</small></span>
  </a>
  <a class="contact-item contact-phone" href="tel:+78005553535">
    <span class="contact-icon" aria-hidden="true">☎</span><span><strong>8 800 555-35-35</strong><small>Тестовый номер · заменить перед запуском</small></span>
  </a>
  <div class="contact-item contact-hours">
    <span class="contact-icon" aria-hidden="true">◷</span><span><strong>Режим работы</strong><small>График уточняется</small></span>
  </div>
  <a class="contact-item contact-max" href="#" data-max-placeholder aria-label="Ссылка на MAX будет добавлена">
    <span class="max-mark" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 5.5A3.5 3.5 0 0 1 7.5 2h9A3.5 3.5 0 0 1 20 5.5v7a3.5 3.5 0 0 1-3.5 3.5H11l-5.5 4v-4.2A3.5 3.5 0 0 1 4 12.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8 8h8M8 11h5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></span><span><strong>MAX</strong><small>Ссылка на чат скоро</small></span>
  </a>
</div></div>
<div class="header-inner">'''
if old not in s: raise Exception('header marker not found')
s=s.replace(old,new,1)

# Product card: make every material clickable and expose its technical/photo card.
pattern=r'function productCard\(p\)\{.*?\n\}'
replacement='''function productCard(p){
 const isRebar=p.category==='rebar';
 const price=p.price==null?'Цена по запросу':isRebar?money(unitPrice(p))+' <small>/ пруток 12 м</small>':money(p.price)+' <small>/ '+p.unit+'</small>';
 const title=`${p.name} <span>${p.size}</span>`;
 const spec=isRebar?REBAR_SPECS[p.diameter]:null;
 const tech=PRODUCT_TECH[p.id]||{};
 const sub=isRebar?`${p.description} · Пруток ${REBAR_BAR_LENGTH} м · теоретическая масса ${formatDecimal(spec.massPerMeter,3)} кг/м`:`${p.description}${tech.massPerMeter?` · ${formatDecimal(tech.massPerMeter,3)} кг/м`:''}`;
 const details=`<button class="details-link" type="button" data-details="${p.id}">Характеристики и фото <span aria-hidden="true">↗</span></button>`;
 const unitNote=isRebar?`<div class="product-unit-note">Цена за метр: <strong>${money(p.price)} / м</strong> · целый пруток ${REBAR_BAR_LENGTH} м: <strong>${money(unitPrice(p))}</strong></div>`:`<div class="product-unit-note">${tech.standard?`Стандарт: ${tech.standard}`:'Типоразмер и стандарт сверяются по партии'}${tech.massPerMeter?` · масса ${formatDecimal(tech.massPerMeter,3)} кг/м`:''}</div>`;
 const qtyLabel=isRebar?'Количество прутков':'Количество в метрах';
 return `<article class="product-card industrial-card ${p.price==null?'is-quote':''}"><div class="visual-panel" data-details="${p.id}" role="button" tabindex="0" aria-label="Открыть характеристики и фотографии: ${p.name} ${p.size}">${visualSvg(p)}</div><div class="product-info"><div class="product-type">${categoryName(p.category)}</div><h3 class="product-title" data-details="${p.id}" role="button" tabindex="0">${title}</h3><div class="product-sub">${sub}</div>${details}${unitNote}<div class="product-price">${price}</div><div class="buy-row"><input class="qty-input" type="number" min="1" step="1" value="1" data-qty="${p.id}" aria-label="${qtyLabel}: ${p.name} ${p.size}"><button class="btn btn-primary" data-add="${p.id}">В корзину</button></div><div class="stock-line">● Наличие и срок поставки уточняются</div></div></article>`;
}'''
s,n=re.subn(pattern,replacement,s,count=1,flags=re.S)
if n!=1: raise Exception(f'productCard replace {n}')

# Add product tech data and galleries after REBAR_SPECS.
marker='''};

let activeCategory = 'all';'''
tech='''};
const PRODUCT_TECH = {
  'channel-10p':{massPerMeter:8.59,standard:'ГОСТ 8240-97',profile:'Горячекатаный П-образный швеллер'},
  'channel-12p':{massPerMeter:10.4,standard:'ГОСТ 8240-97',profile:'Горячекатаный П-образный швеллер'},
  'angle-40':{massPerMeter:2.42,standard:'ГОСТ 8509-93',profile:'Горячекатаный равнополочный уголок'},
  'tube-40x20':{massPerMeter:1.7,standard:'ГОСТ 8645-68',profile:'Прямоугольная электросварная профильная труба'}
};
const PRODUCT_GALLERIES = '''+json.dumps(GALLERIES,ensure_ascii=False,separators=(',',':'))+''';

let activeCategory = 'all';'''
if marker not in s: raise Exception('REBAR specs marker not found')
s=s.replace(marker,tech,1)

# Generalised details modal with 3 fixed-square image slots for every material.
pattern=r'function openProductDetails\(id\)\{.*?\n\}'
replacement='''function openProductDetails(id){
 const p=productById(id);if(!p)return;
 const isRebar=p.category==='rebar';
 const tech=PRODUCT_TECH[p.id]||{};
 const spec=isRebar?REBAR_SPECS[p.diameter]:null;
 const massPerMeter=isRebar?spec.massPerMeter:Number(tech.massPerMeter||0);
 const barMass=isRebar?massPerMeter*REBAR_BAR_LENGTH:null;
 const price=unitPrice(p);
 const gallery=(PRODUCT_GALLERIES[p.category]||[]).map((im,i)=>`<figure class="detail-photo"><a href="${im.source}" target="_blank" rel="noopener" aria-label="Открыть источник фотографии: ${im.label}"><img src="${im.src}" alt="${im.alt}" loading="lazy" decoding="async" onerror="this.classList.add('image-failed');this.alt='Фото-пример временно недоступно'"></a><figcaption><span>${im.label}</span><a href="${im.source}" target="_blank" rel="noopener">Источник ↗</a></figcaption></figure>`).join('');
 const diameterOrSize=isRebar?`Ø ${p.diameter}<small> мм</small>`:p.size;
 const profile=tech.profile||p.description;
 const specCards=isRebar?`
  <div class="detail-spec"><span>Номинальный диаметр</span><strong>${p.diameter} мм</strong></div>
  <div class="detail-spec"><span>Площадь сечения</span><strong>${formatDecimal(spec.area,1)} мм²</strong></div>
  <div class="detail-spec"><span>Теоретическая масса 1 м</span><strong>${formatDecimal(massPerMeter,3)} кг</strong></div>
  <div class="detail-spec"><span>Масса прутка 12 м</span><strong>${formatDecimal(barMass,3)} кг</strong></div>
  <div class="detail-spec"><span>Длина одной штуки</span><strong>${REBAR_BAR_LENGTH} м</strong></div>
  <div class="detail-spec"><span>Цена одного прутка</span><strong>${money(price)}</strong><small>${money(p.price)} за метр</small></div>`:`
  <div class="detail-spec"><span>Типоразмер</span><strong>${p.size}</strong></div>
  <div class="detail-spec"><span>Профиль</span><strong>${profile}</strong></div>
  <div class="detail-spec"><span>Теоретическая масса 1 м</span><strong>${massPerMeter?formatDecimal(massPerMeter,3)+' кг':'Уточняется'}</strong></div>
  <div class="detail-spec"><span>Стандарт</span><strong>${tech.standard||'Уточняется по партии'}</strong></div>
  <div class="detail-spec"><span>Единица заказа</span><strong>Метры</strong></div>
  <div class="detail-spec"><span>Цена</span><strong>${price==null?'По запросу':money(price)+' / м'}</strong></div>`;
 const mech=isRebar?`<div class="detail-section-title">Механические и нормативные характеристики</div><div class="detail-spec-grid">
  <div class="detail-spec"><span>Класс прочности</span><strong>А500С</strong></div>
  <div class="detail-spec"><span>Стандарт</span><strong>ГОСТ 34028-2016</strong></div>
  <div class="detail-spec"><span>Предел текучести</span><strong>≥ 500 МПа</strong></div>
  <div class="detail-spec"><span>Временное сопротивление</span><strong>≥ 600 МПа</strong></div>
  <div class="detail-spec"><span>Относительное удлинение δ₅</span><strong>≥ 14%</strong></div>
  <div class="detail-spec"><span>Свариваемость</span><strong>Гарантируется</strong><small>Для класса А500С при соблюдении требований стандарта</small></div>
 </div>`:'';
 const note=isRebar?'Масса указана теоретическая по сортаменту. Фактическая масса партии может отличаться в пределах допусков стандарта. Длина 12 м принята как единица продажи в этом каталоге; наличие и фактическую длину нужно подтвердить перед заказом.':'Масса указана справочно на 1 погонный метр. Фактические геометрия, марка стали, стандарт, длина и масса подтверждаются сертификатом и документами конкретной партии. Для позиций без опубликованной цены стоимость рассчитает менеджер.';
 const sourceText=isRebar?'Нормативные данные: ГОСТ 34028-2016 и справочный сортамент арматуры.':'Справочные значения массы и стандарт приведены для демонстрации; перед публикацией сверить их с сертификатами и сортаментом поставляемой партии.';
 const addText=isRebar?`Добавить 1 пруток · ${money(price)}`:'Добавить 1 м в заявку';
 const body=document.getElementById('productDetailsBody');
 body.innerHTML=`<div class="detail-hero"><div class="detail-diameter">${diameterOrSize}</div><div class="detail-hero-copy"><strong>${p.name} · ${p.size}</strong><span>${profile}. ${isRebar?'Расчётная длина продажи — 12 м.':'Количество можно указывать в метрах.'}</span></div></div>
 <div class="detail-section-title">Характеристики и масса</div><div class="detail-spec-grid">${specCards}</div>
 ${mech}
 <div class="detail-section-title">Фотографии продукции</div><p class="detail-gallery-note">Три квадратных примера из открытых каталогов поставщиков. Это иллюстрации товара, а не фотографии нашего склада. Позже заменим их вашими снимками с производства без изменения размера окна.</p>
 <div class="detail-photo-grid">${gallery}</div>
 <div class="detail-note">${note}</div><div class="detail-sources">${sourceText}</div>
 <div class="detail-actions"><button class="btn btn-quiet" type="button" data-close="productDetailsOverlay">Закрыть</button><button class="btn btn-primary" type="button" data-add="${p.id}" data-qty-override="1">${addText}</button></div>`;
 const title=document.getElementById('productDetailsTitle');if(title)title.textContent=`${p.name} ${p.size} — характеристики`;
 const overlay=document.getElementById('productDetailsOverlay');overlay.classList.add('open');overlay.setAttribute('aria-hidden','false');
}'''
s,n=re.subn(pattern,replacement,s,count=1,flags=re.S)
if n!=1: raise Exception(f'openProductDetails replace {n}')

# Add product-gallery and contact ribbon styles.
css='''
/* Contact ribbon inspired by the reference header */
.contact-ribbon{background:#0b0e10;border-bottom:1px solid #30383c}
.contact-ribbon-inner{width:min(1240px,calc(100% - 44px));margin:auto;min-height:70px;display:grid;grid-template-columns:1.35fr 1.05fr 1fr auto;align-items:center;gap:18px;padding:9px 0}
.contact-item{display:flex;align-items:center;gap:10px;min-width:0;color:#e9eeee;text-decoration:none}
.contact-icon{width:28px;height:28px;display:grid;place-items:center;color:#e5a62e;font-size:25px;flex:0 0 auto}
.contact-item strong{display:block;font-size:13px;line-height:1.25;white-space:nowrap}
.contact-item small{display:block;color:#9da8ab;font-size:10px;line-height:1.35;margin-top:3px}
.contact-address:hover strong,.contact-phone:hover strong{color:#ff9a60}
.contact-max{justify-self:end;padding:8px 12px;border:1px solid #394347;border-radius:10px;min-width:112px}
.contact-max:hover{border-color:#ff8b45;background:#1a2225}
.max-mark{width:28px;height:28px;display:grid;place-items:center;color:#ff8b45;flex:0 0 auto}
.max-mark svg{width:25px;height:25px}
.header-inner{height:auto;min-height:78px;padding:8px 0}
.detail-photo-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:12px 0 8px}
.detail-photo{margin:0;min-width:0;overflow:hidden;border:1px solid #dce2e4;border-radius:12px;background:#f0f2f3}
.detail-photo>a{display:block;width:100%;aspect-ratio:1/1;overflow:hidden;background:linear-gradient(135deg,#dfe4e6,#879399)}
.detail-photo img{display:block;width:100%;height:100%;object-fit:cover;transition:transform .25s}
.detail-photo a:hover img{transform:scale(1.04)}
.detail-photo img.image-failed{opacity:0;}
.detail-photo figcaption{display:flex;flex-direction:column;gap:3px;padding:7px 8px;font-size:10px;line-height:1.25;color:#26343a}
.detail-photo figcaption a{color:#a7531f;font-weight:800}
.detail-gallery-note{font-size:12px;line-height:1.5;color:#65727a;margin:0 0 10px}
.cutting-toggle{display:flex!important;align-items:center;gap:10px;background:#f6f7f7;border:1px solid #dfe4e6;border-radius:10px;padding:12px 14px}
.cutting-toggle input{width:18px;height:18px;accent-color:#e9782c}
.cutting-help{font-size:11px;color:#69757b;line-height:1.45}
@media(max-width:980px){.contact-ribbon-inner{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 18px;padding:12px 0}.contact-max{justify-self:start}}
@media(max-width:700px){.wrap,.header-inner{width:calc(100% - 28px)}.header-inner{height:auto;min-height:64px;padding:8px 0}.contact-ribbon-inner{width:calc(100% - 28px);grid-template-columns:1fr 1fr;gap:10px}.contact-item{gap:7px}.contact-item strong{font-size:11px;white-space:normal}.contact-item small{font-size:9px}.contact-icon{font-size:20px;width:22px}.contact-max{min-width:0;padding:6px 8px}.detail-photo-grid{gap:6px}.detail-photo figcaption{font-size:9px;padding:6px}}
'''
s=s.replace('</style>',css+'\n</style>',1)

# Add checkout cutting request fields.
old='<label class="form-field full">Комментарий к заказу<textarea name="comment" placeholder="Удобное время, разгрузка, дополнительные пожелания"></textarea></label><div class="form-note">'
new='<label class="form-field full">Комментарий к заказу<textarea name="comment" placeholder="Удобное время, разгрузка, дополнительные пожелания"></textarea></label><label class="form-field full cutting-toggle"><input type="checkbox" name="cutting" value="yes"> Нужна резка металлопроката в размер</label><label class="form-field full">Размеры и схема резки<textarea name="cutting_spec" placeholder="Например: арматура Ø12 мм — 4 отрезка по 3 м; швеллер 10П — 2 отрезка по 2,5 м"></textarea><small class="cutting-help">Стоимость резки не рассчитывается автоматически: менеджер подтвердит возможность, допуски и цену после получения спецификации.</small></label><div class="form-note">'
if old not in s: raise Exception('checkout cutting insertion marker not found')
s=s.replace(old,new,1)

# Extend SEO text and FAQ with cutting workflow.
old='''<p class="seo-intro">Чтобы быстро рассчитать заявку, укажите вид проката, типоразмер, марку стали или стандарт (если они известны), длину либо требуемую массу и количество. Для арматуры в каталоге отдельно показана цена за метр и стоимость целого 12-метрового прутка. Для позиций без опубликованной цены стоимость уточняется по заявке. Необходимость резки, доставки и разгрузки следует согласовать до подтверждения заказа.</p>'''
new='''<p class="seo-intro">Чтобы быстро рассчитать заявку, укажите вид проката, типоразмер, марку стали или стандарт (если они известны), длину либо требуемую массу и количество. Для арматуры в каталоге отдельно показана цена за метр и стоимость целого 12-метрового прутка. Для позиций без опубликованной цены стоимость уточняется по заявке. Нужна резка в размер? Отметьте это при оформлении и укажите длину каждого отрезка и количество. Менеджер подтвердит возможность резки, допустимые отклонения и стоимость услуги отдельно. Доставка и разгрузка также согласуются до подтверждения заказа.</p>'''
if old not in s: raise Exception('SEO intro marker not found')
s=s.replace(old,new,1)
faq_marker='<details><summary>Что означают обозначения швеллера 10П и 12П?</summary><p>Число указывает номинальную высоту профиля в сантиметрах, а буква П — серию с параллельными гранями полок. Для окончательного подбора нужно сверить геометрию, толщины и стандарт конкретной партии.</p></details>'
faq_new=faq_marker+'<details><summary>Можно ли заказать резку металла в размер?</summary><p>Да, оставьте запрос на резку и укажите требуемые длины и количество отрезков по каждой позиции. Возможность, допуски и стоимость резки подтверждаются менеджером отдельно до оформления заказа.</p></details>'
if faq_marker not in s: raise Exception('FAQ marker not found')
s=s.replace(faq_marker,faq_new,1)

# Add MAX placeholder handling and fixed quantity when adding from modal.
old="const add=e.target.closest('[data-add]');if(add){addToCart(add.dataset.add);if(add.closest('#productDetailsOverlay'))closeOverlay('productDetailsOverlay');return}"
new="const add=e.target.closest('[data-add]');if(add){if(add.dataset.qtyOverride){const qtyInput=document.querySelector(`[data-qty=\\\"${add.dataset.add}\\\"]`);if(qtyInput)qtyInput.value=add.dataset.qtyOverride}addToCart(add.dataset.add);if(add.closest('#productDetailsOverlay'))closeOverlay('productDetailsOverlay');return}"
if old not in s: raise Exception('add handler marker not found')
s=s.replace(old,new,1)
old="document.addEventListener('click',e=>{const details=e.target.closest('[data-details]');"
new="document.addEventListener('click',e=>{if(e.target.closest('[data-max-placeholder]')){e.preventDefault();showToast('Ссылка на MAX будет добавлена перед публикацией');return}const details=e.target.closest('[data-details]');"
if old not in s: raise Exception('document click marker not found')
s=s.replace(old,new,1)

# Include cutting request in local demo confirmation.
old="document.getElementById('successText').textContent=`${name}, тестовый заказ ${orderNo} сформирован. В реальной версии заявка будет отправлена менеджеру. Сейчас данные никуда не отправлялись.`;"
new="const cutting=form.get('cutting')==='yes';const cuttingSpec=String(form.get('cutting_spec')||'').trim();const cuttingText=cutting?` Запрос на резку: ${cuttingSpec||'требуется согласование с менеджером'}.`:'';document.getElementById('successText').textContent=`${name}, тестовый заказ ${orderNo} сформирован.${cuttingText} В реальной версии заявка будет отправлена менеджеру. Сейчас данные никуда не отправлялись.`;"
if old not in s: raise Exception('success text marker not found')
s=s.replace(old,new,1)

p.write_text(s,encoding='utf-8')

# Keep the local Industrial comparison file in sync with the production main page.
(ROOT/'01_industrial.html').write_text(s,encoding='utf-8')

# ---- B2B DELIVERY CALCULATOR ----
p=ROOT/'03_b2b.html'
b=p.read_text(encoding='utf-8')
old='<section class="section" id="delivery"><div class="eyebrow">Логистика</div><h2 class="section-title">Доставка и самовывоз</h2><p class="section-lead">Пермь и Пермский край. Стоимость и сроки доставки согласуются по адресу и объёму заказа.</p></section><section class="section" id="about"><div class="eyebrow">Система заказа</div><h2 class="section-title">Одна заявка на весь объект</h2><p class="section-lead">Корзина объединяет все выбранные позиции. После проверки состава можно перейти к форме с контактами и адресом доставки.</p></section>'
new='''<section class="section" id="delivery"><div class="eyebrow">Логистика · тестовый расчёт</div><h2 class="section-title">Калькулятор доставки по Пермскому краю</h2><p class="section-lead">Точка отправления для теста: улица Героев Хасана, Пермь. Номер дома пока не указан, поэтому расстояние до конкретного объекта нужно уточнять по маршруту.</p>
<div class="delivery-calculator" id="deliveryCalculator">
 <div class="delivery-controls">
  <label class="delivery-field">Пример маршрута<select id="deliveryPreset"><option value="kungur">Кунгур, Пермский край · около 99 км</option><option value="custom">Другой населённый пункт / адрес</option></select></label>
  <label class="delivery-field">Куда доставить<input id="deliveryDestination" type="text" value="Кунгур, Пермский край" placeholder="Город, улица, объект"></label>
  <label class="delivery-field">Расстояние от склада, км<input id="deliveryDistance" type="number" min="0" max="1000" step="1" value="99" inputmode="numeric"></label>
  <div class="delivery-result"><span>Предварительная стоимость доставки</span><strong id="deliveryEstimate">7 475 ₽</strong><small id="deliveryFormula">Тестовая модель: 5 000 ₽ + 25 ₽ за каждый километр.</small></div>
  <div class="delivery-weight"><span>Расчётная масса выбранной корзины</span><strong id="deliveryWeight">0 кг</strong></div>
  <a class="delivery-route-link" id="deliveryRouteLink" href="https://yandex.ru/maps/?rtext=улица%20Героев%20Хасана%2C%20Пермь~Кунгур%2C%20Пермский%20край&rtt=auto" target="_blank" rel="noopener">Построить маршрут в Яндекс Картах ↗</a>
  <p class="delivery-disclaimer">Это демонстрационная оценка, а не тариф и не публичная оферта. Формула ограничена диапазоном 5 000–10 000 ₽ и пока не учитывает массу груза, тип машины, погрузку, разгрузку, ожидание и обратный пробег. Итоговую цену подтвердит менеджер.</p>
 </div>
 <div class="delivery-map"><iframe title="Карта Пермского края и Перми" src="https://yandex.ru/map-widget/v1/?ll=56.5%2C58.7&z=6" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe><small>Обзорная карта региона. Для расчёта маршрута используйте ссылку выше.</small></div>
</div>
</section><section class="section" id="about"><div class="eyebrow">Система заказа</div><h2 class="section-title">Одна заявка на весь объект</h2><p class="section-lead">Корзина объединяет выбранные позиции в метрах, килограммах и прутках, показывает расчётную массу и предварительную стоимость известных позиций.</p><div class="bulk-note"><strong>Большой объём или готовая спецификация?</strong><p>Для оптового заказа удобно передать одну ведомость Excel или PDF: наименования, типоразмеры, марку стали, длины, количество, требования к резке и адрес объекта. Менеджер сможет подготовить единое коммерческое предложение, проверить наличие и рассчитать доставку по всей партии.</p></div></section>'''
if old not in b: raise Exception('B2B delivery section marker not found')
b=b.replace(old,new,1)

# B2B calculator styles.
bcss='''
/* B2B delivery estimator */
.delivery-calculator{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,.9fr);gap:18px;margin-top:22px;padding:18px;background:#fff;border:1px solid #dce4e8;border-radius:16px;box-shadow:0 12px 34px rgba(20,42,58,.05)}
.delivery-controls{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-content:start}
.delivery-field{display:flex;flex-direction:column;gap:6px;color:#5f6e77;font-size:11px;font-weight:800}
.delivery-field input,.delivery-field select{width:100%;min-width:0;padding:12px 12px;border:1px solid #d7e0e5;border-radius:9px;background:#f9fbfc;color:#1b2b36;font:inherit;font-size:13px;outline:none}
.delivery-field input:focus,.delivery-field select:focus{border-color:#df9439;box-shadow:0 0 0 3px rgba(223,148,57,.13)}
.delivery-result{grid-column:1/-1;padding:17px 18px;border-radius:12px;background:#183247;color:#fff;display:flex;flex-direction:column;gap:5px}
.delivery-result span,.delivery-weight span{font-size:11px;color:#c1d0d8}
.delivery-result strong{font-size:32px;line-height:1.1;color:#ffb34e}
.delivery-result small{font-size:10px;color:#c1d0d8}
.delivery-weight{grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 13px;background:#f0f4f6;border-radius:10px;color:#1e2e39}
.delivery-weight span{color:#667781}
.delivery-weight strong{font-size:14px}
.delivery-route-link{grid-column:1/-1;display:inline-flex;align-items:center;justify-content:center;padding:12px;border-radius:9px;background:#eaf0f3;color:#1c394b;font-size:12px;font-weight:900}
.delivery-route-link:hover{background:#dce7ed}
.delivery-disclaimer{grid-column:1/-1;margin:0;color:#6a7982;font-size:10px;line-height:1.5}
.delivery-map{min-height:350px;display:flex;flex-direction:column;gap:7px}
.delivery-map iframe{width:100%;height:100%;min-height:320px;border:0;border-radius:12px;background:#e8eef1}
.delivery-map small{font-size:10px;color:#6a7982}
.bulk-note{margin-top:18px;padding:18px;border:1px solid #dce4e8;border-left:4px solid #e49a36;border-radius:12px;background:#fff}
.bulk-note strong{display:block;color:#1b2d39;font-size:15px}
.bulk-note p{margin:7px 0 0;color:#64737c;font-size:12px;line-height:1.65}
@media(max-width:850px){.delivery-calculator{grid-template-columns:1fr}.delivery-map{min-height:260px}.delivery-map iframe{min-height:260px}}
@media(max-width:560px){.delivery-calculator{padding:12px}.delivery-controls{grid-template-columns:1fr}.delivery-field,.delivery-result,.delivery-weight,.delivery-route-link,.delivery-disclaimer{grid-column:1}.delivery-result strong{font-size:28px}}
'''
b=b.replace('</style>',bcss+'\n</style>',1)

# Add calculator logic and update cart mass display when cart changes.
if 'function updateDeliveryEstimate()' not in b:
    # Insert before toggleMiniCart function, after updateCartUI function.
    insert='''
function updateDeliveryEstimate(){
 const distanceEl=document.getElementById('deliveryDistance');
 const destinationEl=document.getElementById('deliveryDestination');
 const estimateEl=document.getElementById('deliveryEstimate');
 const formulaEl=document.getElementById('deliveryFormula');
 const weightEl=document.getElementById('deliveryWeight');
 const routeEl=document.getElementById('deliveryRouteLink');
 if(!distanceEl||!estimateEl)return;
 const raw=Number(distanceEl.value);
 const valid=Number.isFinite(raw)&&raw>=0;
 const km=valid?Math.min(1000,raw):0;
 if(valid){const estimate=Math.min(10000,Math.max(5000,5000+km*25));estimateEl.textContent=money(estimate);formulaEl.textContent=`${formatQty(km)} км · тестовая модель 5 000 ₽ + 25 ₽/км, предел 10 000 ₽.`}
 else{estimateEl.textContent='Укажите км';formulaEl.textContent='Введите расстояние после построения маршрута.'}
 if(weightEl)weightEl.textContent=`${formatQty(totalWeight())} кг`;
 if(routeEl){const dest=(destinationEl?.value||'Кунгур, Пермский край').trim();const route=`улица Героев Хасана, Пермь~${dest||'Кунгур, Пермский край'}`;routeEl.href='https://yandex.ru/maps/?rtext='+encodeURIComponent(route)+'&rtt=auto'}
}
function setDeliveryPreset(){
 const preset=document.getElementById('deliveryPreset');const dest=document.getElementById('deliveryDestination');const distance=document.getElementById('deliveryDistance');
 if(!preset||!dest||!distance)return;
 if(preset.value==='kungur'){dest.value='Кунгур, Пермский край';distance.value='99'}
 else{dest.value='';distance.value='';dest.placeholder='Введите адрес или населённый пункт';distance.placeholder='Введите расстояние в км'}
 updateDeliveryEstimate();
}
'''
    marker='function toggleMiniCart(force)'
    if marker not in b: raise Exception('B2B insert logic marker missing')
    b=b.replace(marker,insert+marker,1)

# Add updateDeliveryEstimate to updateCartUI before its closing brace.
old='const mini=document.getElementById(\'miniCartButton\');if(mini)mini.classList.toggle(\'has-items\',count>0);\n}'
new='const mini=document.getElementById(\'miniCartButton\');if(mini)mini.classList.toggle(\'has-items\',count>0);\n  updateDeliveryEstimate();\n}'
if old not in b: raise Exception('B2B updateCartUI end marker not found')
b=b.replace(old,new,1)

# Add delivery listeners before initial render.
marker='renderProducts();updateCartUI();'
listeners='''document.getElementById('deliveryPreset')?.addEventListener('change',setDeliveryPreset);
document.getElementById('deliveryDistance')?.addEventListener('input',updateDeliveryEstimate);
document.getElementById('deliveryDestination')?.addEventListener('input',updateDeliveryEstimate);
renderProducts();updateCartUI();updateDeliveryEstimate();'''
if marker not in b: raise Exception('B2B initial render marker missing')
b=b.replace(marker,listeners,1)
p.write_text(b,encoding='utf-8')

# ---- START HERE ----
start=(ROOT/'START_HERE.html').read_text(encoding='utf-8')
start=start.replace('Сейчас обновлён Industrial: фоновая фотография на весь первый экран, характеристики А500С и расчёт арматуры целыми прутками по 12 м. Остальные дизайны оставлены для сравнения.','Industrial дополнен контактной шапкой, карточками характеристик с фотогалереями и заявкой на резку. B2B получил тестовый калькулятор доставки и расчёт массы корзины. Editorial оставлен для сравнения.')
start=start.replace('Рабочий интерфейс со встроенной навигацией, быстрым поиском и компактным списком позиций.','Рабочий интерфейс закупщика: штуки, метры, килограммы, расчёт массы и тестовая оценка доставки по Пермскому краю.')
start=start.replace('Industrial обновлён. Цены остаются демонстрационными, форма локальная: заявки пока не отправляются менеджеру.','Industrial обновлён. B2B-калькулятор доставки демонстрационный. Заявки локальные: данные не отправляются менеджеру. Фото товаров взяты как временные примеры из открытых каталогов; перед публичным запуском их нужно заменить собственными или получить разрешение правообладателей.')
(ROOT/'START_HERE.html').write_text(start,encoding='utf-8')

# ---- PRODUCT PAGES / PRODUCT + OFFER STRUCTURED DATA ----
products=[
 (6,12,0.222,28.3,144),(8,21,0.395,50.3,252),(10,31,0.617,78.5,372),(12,45,0.888,113.1,540),
 (14,60,1.208,153.9,720),(16,80,1.578,201.1,960),(18,147,1.998,254.5,1764),(20,199,2.466,314.2,2388)
]
rebar_img=GALLERIES['rebar'][0]['src']
for dia,per_m,mass,area,rod_price in products:
    rod_mass=mass*12
    slug=f'armatura-a500s-{dia}-mm.html'
    title=f'Арматура А500С {dia} мм в Перми — {rod_price:,} ₽ за пруток 12 м | Металл Пермь 59'.replace(',',' ')
    desc=f'Арматура А500С Ø{dia} мм в Перми. Цена {per_m} ₽/м и {rod_price} ₽ за целый пруток 12 м. Теоретическая масса {mass:.3f} кг/м, масса прутка {rod_mass:.3f} кг. Наличие уточняется.'
    product_name=f'Арматура А500С Ø{dia} мм, пруток 12 м'
    schema={
      '@context':'https://schema.org',
      '@type':'Product',
      'name':product_name,
      'description':desc,
      'sku':f'MP59-A500S-{dia}-12M',
      'image':[rebar_img],
      'category':'Арматурный прокат',
      'offers':{
        '@type':'Offer',
        'price':str(rod_price),
        'priceCurrency':'RUB',
        'itemCondition':'https://schema.org/NewCondition',
        'seller':{'@type':'Organization','name':'Металл Пермь 59'}
      }
    }
    page=f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#17232b">
<meta property="og:type" content="product"><meta property="og:locale" content="ru_RU"><meta property="og:site_name" content="Металл Пермь 59"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{html.escape(rebar_img)}">
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False,separators=(',',':'))}</script>
<style>:root{{--accent:#ed812f;--ink:#17232b;--muted:#5e6b73;--line:#dce2e5;--paper:#f4f6f7}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 Inter,Arial,sans-serif}}a{{color:inherit;text-decoration:none}}.wrap{{width:min(1080px,calc(100% - 36px));margin:auto}}header,footer{{background:#14232c;color:#fff;padding:18px 0}}header .inner{{display:flex;justify-content:space-between;align-items:center;gap:20px}}header nav{{display:flex;gap:18px;font-size:13px;font-weight:700;color:#d9e1e5}}.hero{{background:linear-gradient(115deg,rgba(13,22,28,.97),rgba(22,36,45,.92));color:#fff;padding:58px 0}}.eyebrow{{font-size:11px;text-transform:uppercase;letter-spacing:.2em;color:#ffad6e;font-weight:900}}h1{{font-size:clamp(32px,5vw,54px);line-height:1.05;max-width:850px;margin:14px 0}}.hero p{{max-width:760px;color:#d0d9de}}.price{{font-size:34px;font-weight:950;color:#ffad6e;margin:20px 0 3px}}.subprice{{color:#d0d9de;font-size:13px}}.btn{{display:inline-flex;padding:13px 18px;border-radius:9px;background:var(--accent);color:#171717;font-weight:900;font-size:13px;margin:18px 8px 0 0}}main{{padding:34px 0 60px}}.panel{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:24px;margin-bottom:18px}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.spec{{padding:14px;border:1px solid var(--line);border-radius:10px}}.spec small{{display:block;color:var(--muted);font-size:10px;text-transform:uppercase;font-weight:800}}.spec strong{{font-size:18px}}.note{{font-size:12px;color:#68757c;background:#f5f7f8;padding:13px;border-radius:9px}}@media(max-width:700px){{header nav{{display:none}}.panel{{padding:18px}}.grid{{grid-template-columns:1fr}}}}</style></head><body>
<header><div class="wrap inner"><a href="index.html"><strong>МЕТАЛЛ ПЕРМЬ 59</strong></a><nav><a href="index.html#catalog">Каталог</a><a href="armatura.html">Вся арматура</a><a href="profilnaya-truba.html">Профильная труба</a><a href="ugolok.html">Уголок</a><a href="shveller.html">Швеллер</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">Металлопрокат · Пермь и Пермский край</div><h1>{html.escape(product_name)} в Перми</h1><p>Арматура периодического профиля класса А500С для армирования железобетонных конструкций. В каталоге Металл Пермь 59 единица продажи для этой позиции — целый пруток длиной 12 метров.</p><div class="price">{rod_price:,} ₽ / пруток</div><div class="subprice">{per_m} ₽ за метр · 12 м в одном прутке · ориентировочная масса {rod_mass:.3f} кг</div><a class="btn" href="index.html?category=rebar#catalog">Заказать в каталоге</a><a class="btn" href="armatura.html">Все диаметры арматуры</a></div></section>
<main><div class="wrap"><section class="panel"><h2>Технические характеристики</h2><div class="grid"><div class="spec"><small>Класс</small><strong>А500С</strong></div><div class="spec"><small>Диаметр</small><strong>{dia} мм</strong></div><div class="spec"><small>Стандарт</small><strong>ГОСТ 34028-2016</strong></div><div class="spec"><small>Площадь сечения</small><strong>{area:.1f} мм²</strong></div><div class="spec"><small>Теоретическая масса 1 м</small><strong>{mass:.3f} кг</strong></div><div class="spec"><small>Масса прутка 12 м</small><strong>{rod_mass:.3f} кг</strong></div><div class="spec"><small>Цена за метр</small><strong>{per_m} ₽</strong></div><div class="spec"><small>Цена за пруток 12 м</small><strong>{rod_price} ₽</strong></div></div><p class="note">Масса теоретическая по сортаменту. Фактическая масса партии может отличаться в пределах допусков. Наличие, сертификат качества и окончательную цену перед отгрузкой подтверждает поставщик. Фото на странице — иллюстрация из открытого каталога, не фотография склада Металл Пермь 59.</p></section>
<section class="panel"><h2>Как заказать арматуру А500С Ø{dia} мм</h2><p>Укажите количество целых прутков, требуемую длину резки (если нужна), адрес объекта и условия разгрузки. Для заказа в метрах или килограммах можно перейти в B2B-калькулятор и проверить эквивалентный вес партии.</p><a class="btn" href="index.html?category=rebar#catalog">Открыть каталог</a><a class="btn" href="03_b2b.html">Калькулятор закупщика</a></section>
</div></main><footer><div class="wrap">Металл Пермь 59 · Цена указана за один 12-метровый пруток. Наличие подтверждается перед заказом.</div></footer></body></html>'''
    (ROOT/slug).write_text(page,encoding='utf-8')

# Add all individual diameter pages to the category page as a crawlable product list.
arm=ROOT/'armatura.html'
a=arm.read_text(encoding='utf-8')
# Add a price column to existing table rows.
for dia,per_m,mass,area,rod_price in products:
    old=f'<tr><td>А500С Ø{dia} мм</td><td>{mass:.3f}</td><td>{mass*12:.3f}</td></tr>'
    new=f'<tr><td><a href="armatura-a500s-{dia}-mm.html">А500С Ø{dia} мм</a></td><td>{mass:.3f}</td><td>{mass*12:.3f}</td><td>{per_m} ₽/м</td><td><strong>{rod_price} ₽/пруток</strong></td><td><a href="armatura-a500s-{dia}-mm.html">Карточка →</a></td></tr>'
    if old in a: a=a.replace(old,new,1)
# update table headings if original table is present
old='<th>Позиция</th><th>Теоретическая масса, кг/м</th><th>Масса прутка 12 м, кг</th>'
new='<th>Позиция</th><th>Теоретическая масса, кг/м</th><th>Масса прутка 12 м, кг</th><th>Цена, ₽/м</th><th>Цена, ₽/пруток</th><th>Карточка</th>'
if old in a: a=a.replace(old,new,1)
# Add note about per-rod offers before the request panel.
insert='<section class="panel"><h2>Отдельные карточки диаметров и цены</h2><p>Для каждого диаметра создана отдельная индексируемая карточка товара с ценой за целый 12-метровый пруток и структурированной разметкой Product/Offer. Наличие и актуальность прайса всё равно подтверждаются перед продажей.</p><div class="diameter-links">'+''.join(f'<a href="armatura-a500s-{d}-mm.html">А500С Ø{d} мм · {rp} ₽/пруток</a>' for d,pm,m,ar,rp in products)+'</div></section>'
anchor='<section class="panel"><h2>Как оформить заявку</h2>'
if anchor in a: a=a.replace(anchor,insert+anchor,1)
# Add small style for diameter links.
a=a.replace('</style>', '.diameter-links{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin-top:16px}.diameter-links a{padding:11px 12px;border:1px solid var(--line);border-radius:9px;color:#a9531c;font-weight:800;font-size:13px}@media(max-width:600px){.diameter-links{grid-template-columns:1fr}}\n</style>',1)
arm.write_text(a,encoding='utf-8')

# Update sitemap template with all product pages.
sitemap='''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://YOUR-DOMAIN/</loc></url>
  <url><loc>https://YOUR-DOMAIN/armatura.html</loc></url>
  <url><loc>https://YOUR-DOMAIN/profilnaya-truba.html</loc></url>
  <url><loc>https://YOUR-DOMAIN/ugolok.html</loc></url>
  <url><loc>https://YOUR-DOMAIN/shveller.html</loc></url>
'''+''.join(f'  <url><loc>https://YOUR-DOMAIN/armatura-a500s-{d}-mm.html</loc></url>\n' for d,pm,m,ar,rp in products)+'''</urlset>
'''
(ROOT/'sitemap.xml.template').write_text(sitemap,encoding='utf-8')

# robots.txt remains domain-agnostic until the real hostname is provided.
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\n\n# После выбора домена добавьте: Sitemap: https://ВАШ-ДОМЕН/sitemap.xml\n',encoding='utf-8')

# Update SEO plan notes.
seo=(ROOT/'SEO_PLAN.md').read_text(encoding='utf-8')
seo=seo.replace('`03_b2b.html` — тестовый B2B-прототип с выбором единиц и расчётом массы.','`03_b2b.html` — тестовый B2B-прототип с выбором единиц, расчётом массы и демонстрационным калькулятором доставки.')
seo=seo.replace('`Product`/`Offer` разметка пока не добавлена: в каталоге нет утверждённых коммерческих цен/наличия и отдельных постоянных URL каждой товарной позиции. Для Google merchant/product results нужна отдельная страница товара с достоверными данными.','Для арматуры созданы отдельные URL по каждому диаметру (`armatura-a500s-6-mm.html` … `armatura-a500s-20-mm.html`) с `Product`/`Offer` JSON-LD. В Offer указана цена целого 12-метрового прутка, а не метра. Наличие намеренно не размечается, поскольку остатки пока не подтверждены. Перед публикацией заменить демонстрационные фотографии на собственные/лицензированные и после подтверждения домена добавить абсолютные canonical/URL.')
seo=seo.replace('`robots.txt` и `sitemap.xml.template` — подготовлены как шаблоны. Sitemap нельзя завершить без реального домена.','`robots.txt` и `sitemap.xml.template` — подготовлены как шаблоны; sitemap дополнен восемью карточками диаметров. Завершить абсолютные URL и canonical нельзя без реального домена.')
seo += '\n\n## Новые функции в этой итерации\n\n- Industrial: контактная шапка (адрес без номера дома, тестовый телефон, график «уточняется», заглушка MAX), три квадратных фото-примера в карточке каждого вида товара, запрос резки в размере при оформлении.\n- B2B: калькулятор доставки с примером маршрута от ул. Героев Хасана до Кунгура (~99 км) и условной тестовой формулой 5 000 ₽ + 25 ₽/км, ограниченной диапазоном 5 000–10 000 ₽. Это не тариф перевозчика и не коммерческая оферта.\n- Фото в галереях взяты из открытых страниц поставщиков для демонстрации. Открытая доступность не означает разрешение на коммерческое копирование; до публикации заменить на собственные снимки или получить разрешение. Источники перечислены в `PHOTO_SOURCES.txt`.\n'
(ROOT/'SEO_PLAN.md').write_text(seo,encoding='utf-8')

# Image source and rights notes.
photo_lines=['ФОТО-ПРИМЕРЫ ДЛЯ ТЕСТОВОЙ ГАЛЕРЕИ','',
'Изображения загружаются напрямую с публичных страниц каталогов. Они демонстрационные и не являются фотографиями склада/производства Металл Пермь 59.',
'Открытая доступность изображения в интернете не означает лицензию на коммерческое использование. Перед публикацией на коммерческом сайте замените фото своими или получите письменное разрешение правообладателя.','']
for cat,items in GALLERIES.items():
    photo_lines.append(cat.upper())
    for im in items: photo_lines.append(f"- {im['label']}: {im['source']}\n  Файл изображения: {im['src']}")
    photo_lines.append('')
(ROOT/'PHOTO_SOURCES.txt').write_text('\n'.join(photo_lines),encoding='utf-8')

# README updates.
readme='''METALL PERM 59 — ОБНОВЛЁННЫЙ ТЕСТОВЫЙ ПРОЕКТ

ФАЙЛЫ
- index.html — основная главная Industrial для будущей публикации.
- 01_industrial.html — локальная копия Industrial для сравнения.
- 02_editorial.html — Editorial без изменений.
- 03_b2b.html — B2B с единицами шт./м/кг и тестовым калькулятором доставки.
- START_HERE.html — локальный переключатель дизайнов, не публиковать как главную.
- armatura.html, profilnaya-truba.html, ugolok.html, shveller.html — SEO-страницы категорий.
- armatura-a500s-*-mm.html — восемь карточек арматуры с Product/Offer JSON-LD.
- sitemap.xml.template — шаблон sitemap, заменить YOUR-DOMAIN после выбора домена.
- PHOTO_SOURCES.txt — источники демонстрационных фотографий и права использования.

ЧТО ИЗМЕНИЛОСЬ
1. Industrial получил контактную полосу: адрес «г. Пермь, ул. Героев Хасана» без выдуманного номера дома, тестовый телефон 8 800 555-35-35, график работы «уточняется», кнопку-заглушку MAX.
2. В карточках всех материалов открывается окно характеристик с тремя квадратными фотографиями-примерами.
3. В оформлении Industrial добавлен запрос резки в размер и поле для спецификации резки. Цена услуги не рассчитывается автоматически.
4. B2B получил калькулятор доставки. Пример: ул. Героев Хасана — Кунгур, около 99 км. Тестовая формула: 5 000 + 25 ₽/км, предел 10 000 ₽. Это не тариф и не оферта; вес и тип транспорта пока не учитываются.
5. Восемь карточек А500С имеют Offer цену за один целый 12-метровый пруток. Наличие не заявляется, так как оно не подтверждено.

ВАЖНО ПЕРЕД ПУБЛИКАЦИЕЙ
- Заменить тестовый телефон на настоящий.
- Добавить номер дома/точный адрес склада, рабочие часы и ссылку MAX.
- Заменить демонстрационные фотографии на собственные или получить разрешение на использование чужих.
- Подтвердить цены, НДС, наличие, длины, минимальные партии и стандарты по фактическим сертификатам поставки.
- Вставить домен в sitemap, настроить canonical, HTTPS, 301-редирект, Яндекс Вебмастер, Google Search Console и аналитику.
- Формы пока работают локально в демо-режиме: данные не уходят менеджеру.
'''
(ROOT/'README.txt').write_text(readme,encoding='utf-8')

# Build delivery archive and separate convenient files.
# Sync production main to local Industrial copy after all modifications.
(ROOT/'01_industrial.html').write_text((ROOT/'index.html').read_text(encoding='utf-8'),encoding='utf-8')
zip_path=Path('/mnt/data/metal_perm59_final_iteration.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for f in sorted(ROOT.iterdir()):
        if f.is_file() and f.name not in {'update_project.py','metal_perm59_seo_b2b_package.zip'}:
            z.write(f,arcname=f.name)
print('BUILT',zip_path,zip_path.stat().st_size)
print('FILES',len([x for x in ROOT.iterdir() if x.is_file()]))
