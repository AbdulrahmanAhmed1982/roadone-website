"""Accounting service packages and prices, from the owner's spec
"Road One Services — Accounting Services Web Content Specification" (Dec 2026).

Prices, timelines, scope, requirements and deliverables are the owner's own figures: do not change them
without the owner. The CT deregistration penalty is stated from Cabinet Decision No. 75 of 2023 (verified).
"""

Y, N = True, False

PKG_UI = {
    'ar': dict(
        title='الباقات والأسعار | روود ون للإستشارات الضريبية',
        desc='باقات المحاسبة وضريبة الشركات والتدقيق والتصفية بأسعار ومدد تنفيذ واضحة: إلغاء تسجيل ضريبة الشركات، باقات المحاسبة، التدقيق والاستشارات المالية، وتصفية الشركات.',
        h1='الباقات والأسعار',
        lead='أسعار واضحة ومدد تنفيذ تقديرية لخدمات المحاسبة وضريبة الشركات والتدقيق والتصفية، مع ما نحتاجه منك وما تستلمه في النهاية.',
        kicker='خدمات المحاسبة',
        nav='الباقات والأسعار',
        overview_h='نظرة سريعة على الأسعار والمدد',
        col_service='الخدمة / الباقة', col_fee='الرسوم', col_time='المدة التقديرية',
        scope='نطاق الخدمة', req='ما نحتاجه منك', out='ما تستلمه', features='المقارنة بين الباقات', feature='الميزة والنطاق',
        fee='الرسوم', time='المدة التقديرية', choose='اطلب هذه الباقة', ask='اسأل عن هذه الخدمة',
        yes='متاح', no='غير متاح',
        note='الأسعار بالدرهم الإماراتي وقد تخضع لضريبة القيمة المضافة. المدد تقديرية وتعتمد على اكتمال المستندات وسرعة الجهات الحكومية. يُحدَّد النطاق النهائي في عرض مكتوب قبل البدء.',
        teaser_eb='باقات بأسعار واضحة', teaser_h='اعرف التكلفة والمدة قبل أن تبدأ',
        teaser_lead='باقات محاسبة وضريبة شركات وتدقيق وتصفية، لكل منها نطاق ومخرجات ومدة محددة.',
        from_='تبدأ من', all='كل الباقات والأسعار', group='الباقات',
        badge='الأشمل', includes='تشمل:', plus='كل ما في {name}، بالإضافة إلى:', more='+{n} ضمن جدول المقارنة',
        compare='قارن الباقات', currency='درهم إماراتي',
    ),
    'en': dict(
        title='Packages & Pricing | Road One Tax Consultancy',
        desc='Accounting, Corporate Tax, audit and liquidation packages with clear fees and timelines: CT deregistration, accounting packages, audit and financial advisory, and company liquidation.',
        h1='Packages & Pricing',
        lead='Clear fees and estimated timelines for accounting, Corporate Tax, audit and liquidation services, with what we need from you and what you receive.',
        kicker='Accounting services',
        nav='Packages & Pricing',
        overview_h='Fees and timelines at a glance',
        col_service='Service / Package', col_fee='Fees', col_time='Estimated timeline',
        scope='Scope of service', req='What we need from you', out='What you receive', features='Package comparison', feature='Features & scope',
        fee='Fees', time='Estimated timeline', choose='Request this package', ask='Ask about this service',
        yes='Included', no='Not included',
        note='Prices are in UAE dirhams and may be subject to VAT. Timelines are estimates and depend on complete documents and government processing. The final scope is confirmed in a written proposal before work starts.',
        teaser_eb='Clear packages', teaser_h='Know the cost and timeline before you start',
        teaser_lead='Accounting, Corporate Tax, audit and liquidation packages, each with a defined scope, deliverables and timeline.',
        from_='From', all='All packages & pricing', group='Packages',
        badge='Most comprehensive', includes='Includes:', plus='Everything in {name}, plus:', more='+{n} more in the comparison',
        compare='Compare packages', currency='UAE dirham',
    ),
}

# price: number in AED; per: None | 'year' | 'month_year'
PACKAGES = [
    dict(
        id='ct-deregistration', icon='receipt', from_price=2100,
        ar=dict(title='إلغاء التسجيل في ضريبة الشركات',
                lead='نساعدك على إلغاء تسجيلك في ضريبة الشركات لدى الهيئة الاتحادية للضرائب بعد شطب الشركة أو تصفيتها.',
                scope=['تقديم الإقرار الضريبي النهائي لضريبة الشركات', 'تقديم طلب إلغاء التسجيل في ضريبة الشركات لدى الهيئة'],
                req=['بيانات الدخول إلى حساب الهيئة الاتحادية للضرائب', 'شهادة شطب الشركة', 'تقرير التصفية',
                     'بيانات مالية موقعة ومختومة (من آخر فترة ضريبية حتى تاريخ الشطب)', 'سداد رسوم الخدمة'],
                out=['شهادة إلغاء التسجيل في ضريبة الشركات'],
                notice='تنبيه: يجب تقديم طلب إلغاء التسجيل خلال 3 أشهر من توقف النشاط أو شطب الرخصة. التأخر يعرّض المسجل لغرامة 1,000 درهم ثم 1,000 درهم شهرياً بحد أقصى 10,000 درهم (قرار مجلس الوزراء رقم 75 لسنة 2023).'),
        en=dict(title='Corporate Tax (CT) Deregistration',
                lead='We help you cancel your Corporate Tax registration with the Federal Tax Authority (FTA) after the company is cancelled or liquidated.',
                scope=['Final Corporate Tax return filing', 'Corporate Tax deregistration application with the FTA'],
                req=['FTA login credentials', 'Company cancellation certificate', 'Liquidation report',
                     'Signed and stamped financial statements (from the last tax period until company cancellation)', 'Service fee payment'],
                out=['Corporate Tax deregistration certificate'],
                notice='Note: the deregistration application is due within 3 months of ceasing business or cancelling the licence. Late submission carries a penalty of AED 1,000, then AED 1,000 each month, up to AED 10,000 (Cabinet Decision No. 75 of 2023).'),
        src='https://uaelegislation.gov.ae/en/legislations/2161',
        plans=[dict(key='dereg', name={'ar': 'خدمة إلغاء التسجيل في ضريبة الشركات', 'en': 'Corporate Tax Deregistration'}, price=2100, per=None,
                    time={'ar': 'من 3 إلى 13 أسبوعاً', 'en': '3 to 13 weeks'})],
    ),
    dict(
        id='ct-accounting', icon='ledger', from_price=1200,
        ar=dict(title='باقات ضريبة الشركات والمحاسبة المستمرة',
                lead='ضريبة الشركات ضريبة مباشرة على صافي دخل الشركات والأعمال، وعلى جميع منشآت المناطق الحرة التسجيل وتقديم الإقرار. صُممت هذه الباقات للمنشآت ذات حجم المعاملات المعدوم أو المنخفض أو المتوسط.',
                req=['نسخ الهوية الإماراتية وجوازات السفر لجميع الشركاء', 'بيانات الدخول إلى حساب الهيئة (إن كنت مسجلاً)', 'شهادتا القيمة المضافة وضريبة الشركات (إن وجدتا)',
                     'ميزان المراجعة الافتتاحي (إن وجد)', 'سجلات المحاسبة: فواتير المشتريات والمصروفات، فواتير المبيعات، كشوف الحساب البنكية، وكشوف الرواتب (إن وجدت)',
                     'إقرار موقّع', 'سداد رسوم الخدمة'],
                out=['تسجيل ضريبة الشركات وتقديم الإقرار السنوي', 'حسابات إدارية سنوية', 'خدمات إضافية حسب الباقة كما في جدول المقارنة']),
        en=dict(title='Corporate Tax & Ongoing Accounting Packages',
                lead='Corporate Tax is a direct tax on the net income of corporations and businesses, and every Free Zone entity must register and file a CT return. These packages suit entities with no, low or moderate transaction volumes.',
                req=["All shareholders' Emirates ID and passport copies", 'FTA login credentials (if already registered)', 'VAT and CT certificates (if available)',
                     'Opening trial balance (if available)', 'Bookkeeping records: purchase and expense bills, sales invoices, bank statements, and salary workings (if applicable)',
                     'Signed declaration', 'Service fee payment'],
                out=['Corporate Tax registration and annual return filing', 'Yearly management accounts', 'Further services by package, as in the comparison table']),
        plans=[dict(key='starter', name={'ar': 'باقة البداية', 'en': 'Starter'}, price=1200, per='year', time={'ar': '20 يوم عمل', 'en': '20 business days'}),
               dict(key='300', name={'ar': 'باقة 300', 'en': '300'}, price=10800, per='year', time={'ar': '20 يوم عمل', 'en': '20 business days'})],
        matrix=[
            ({'ar': 'إمساك الدفاتر (الحد الأقصى للمعاملات شهرياً)', 'en': 'Bookkeeping (max. transactions / month)'}, ['2', '300']),
            ({'ar': 'التسجيل في ضريبة الشركات', 'en': 'Corporate Tax registration'}, [Y, Y]),
            ({'ar': 'تقديم إقرار ضريبة الشركات (سنوياً)', 'en': 'Corporate Tax return filing (yearly)'}, [Y, Y]),
            ({'ar': 'إعداد الحسابات الإدارية (سنوياً)', 'en': 'Management accounts preparation (yearly)'}, ['1', '1']),
            ({'ar': 'مكالمات استشارية (دقائق سنوياً)', 'en': 'Advisory calls (minutes / year)'}, ['15', '1,200']),
            ({'ar': 'التسجيل في ضريبة القيمة المضافة', 'en': 'VAT registration'}, [N, Y]),
            ({'ar': 'إقرارات القيمة المضافة (ربع سنوية)', 'en': 'VAT return filings (quarterly)'}, [N, Y]),
            ({'ar': 'طلبات استرداد القيمة المضافة', 'en': 'VAT refund filings'}, [N, Y]),
            ({'ar': 'قوائم مالية شهرية', 'en': 'Monthly financial statements'}, [N, Y]),
            ({'ar': 'تعديل بيانات الحساب لدى الهيئة', 'en': 'FTA profile amendments'}, [N, Y]),
            ({'ar': 'مراجعة مالية سنوية', 'en': 'Annual financial review'}, [N, Y]),
            ({'ar': 'معالجة الرواتب (الحد الأقصى للموظفين)', 'en': 'Payroll processing (max. employees)'}, [N, '50']),
            ({'ar': 'أرشفة المستندات', 'en': 'Documents archiving'}, [N, Y]),
            ({'ar': 'مدير حساب مخصص', 'en': 'Dedicated account manager'}, [N, Y]),
        ],
    ),
    dict(
        id='audit-advisory', icon='chart', from_price=3000,
        ar=dict(title='التدقيق المالي والاستشارات والتخطيط المالي',
                lead='تدقيق مالي واستشارات استراتيجية ونماذج مالية تدعم الامتثال وتجديد الرخصة ونمو الأعمال.'),
        en=dict(title='Financial Audit, Advisory & Forecasting',
                lead='Financial auditing, strategic advisory and financial modelling that support compliance, licence renewal and business growth.'),
        subs=[
            dict(key='audit', price=3000, per=None, time={'ar': '14 يوم عمل', 'en': '14 business days'},
                 ar=dict(name='تقرير التدقيق المالي',
                         text='نساعدك على تدقيق التقارير المالية للشركة عن السنة المالية. يفحص التقرير المدقَّق محاسبٌ قانوني معتمد من وزارة الاقتصاد للتأكد من الدقة والالتزام بمعايير التدقيق والمبادئ المحاسبية، وهو شرط أساسي لتجديد رخصة الشركة.',
                         req=['الهوية الإماراتية للمفوض بالتوقيع', 'القوائم المالية (الأرباح والخسائر، الميزانية العمومية، ميزان المراجعة، قائمة التدفقات النقدية)'],
                         out=['قوائم مالية مدققة', 'تقرير تدقيق موقع ومختوم']),
                 en=dict(name='Financial Audit Report',
                         text="We help you audit the company's financial reports for the fiscal year. An audited report is examined by a certified accountant accredited by the Ministry of Economy for accuracy and adherence to auditing standards and accounting principles. It is a prerequisite for company licence renewal.",
                         req=['Emirates ID of the authorised signatory', 'Financial statements (P&L, balance sheet, trial balance, cash flow statement)'],
                         out=['Audited financial statements', 'Signed and stamped audit report'])),
            dict(key='advisory', price=3000, per='month_year', time={'ar': '7 أيام عمل', 'en': '7 business days'},
                 ar=dict(name='الاستشارات المالية',
                         text='استشارات مالية استراتيجية مستمرة طوال العام تشمل: التنبؤ المالي والموازنات، إدارة التدفقات النقدية، إدارة المخاطر المالية، رأس المال العامل، استشارات الشركات الناشئة، وخفض التكاليف.',
                         req=['بيانات جهة التواصل (الاسم، رقم الهاتف، البريد الإلكتروني) ووصف للاستشارة المطلوبة',
                              'أحدث القوائم المالية (قائمة الدخل والميزانية العمومية)', 'قائمة بالأسئلة أو الموضوعات المطلوب مناقشتها'],
                         out=['90 دقيقة شهرياً من الاستشارات المالية عبر مكالمات الفيديو', 'توصيات مالية مخصصة', 'خطوات عملية محددة']),
                 en=dict(name='Financial Advisory',
                         text='Ongoing strategic financial advice throughout the year, covering financial forecasting and budgeting, cash flow management, financial risk management, working capital, start-up advisory and cost optimisation.',
                         req=['Point of contact details (name, phone, email) and a description of the advice needed',
                              'Recent financial statements (income statement and balance sheet)', 'A list of questions or topics for the sessions'],
                         out=['90 minutes of financial advisory video calls per month', 'Tailored financial recommendations', 'Specific, actionable next steps'])),
            dict(key='forecast', price=6000, per=None, time={'ar': '10 أيام عمل', 'en': '10 business days'},
                 ar=dict(name='تقرير التنبؤ المالي والموازنات',
                         text='تقديرات منظمة لوضع المنشأة المالي في الماضي والحاضر والمستقبل لدعم قرارات الإدارة.',
                         req=['بيانات جهة التواصل', 'القوائم المالية التاريخية (آخر 3 إلى 5 سنوات)', 'بيانات دراسة السوق (إن وجدت)'],
                         out=['توقعات الإيرادات والمصروفات لمدة تصل إلى 3 سنوات', 'ملف Excel بالتحليل التفصيلي والتحديات والفرص المالية']),
                 en=dict(name='Forecasting & Budgeting Report',
                         text="Structured estimates of the business's past, current and projected financial position to guide management decisions.",
                         req=['Point of contact details', 'Historical financial statements (last 3 to 5 years)', 'Market research data (if available)'],
                         out=['Up to 3-year revenue and expense projections', 'Excel workbook with detailed analysis of financial challenges and opportunities'])),
        ],
    ),
    dict(
        id='liquidation', icon='building', from_price=1000,
        ar=dict(title='خدمات تصفية الشركات',
                lead='نساعد الشركات على التصفية أو الإغلاق الطوعي لجميع أعمالها. الخدمة مناسبة للشركات ذات النشاط المحدود أو المتوقف، مع إنجاز المستندات النظامية وشهادات براءة الذمة الحكومية.',
                req=['قوائم مالية مدققة', 'فواتير المبيعات والمشتريات والمصروفات', 'كشف الحساب البنكي وخطاب إغلاق الحساب', 'تفاصيل الرواتب المدفوعة',
                     'قرار مجلس الإدارة أو الشركاء', 'شهادتا القيمة المضافة وضريبة الشركات', 'سداد رسوم الخدمة'],
                notice='مهم: يجب أن يطابق تاريخ قرار الشركاء وخطاب تعيين المصفّي تاريخ تقديم الطلب تماماً.'),
        en=dict(title='Company Liquidation Services',
                lead='We support businesses winding up or voluntarily closing all operations. Designed for companies with minimal or no recent activity, with all statutory documents and government clearances completed.',
                req=['Audited financial statements', 'Sales, purchase and expense invoices', 'Bank statement and bank closure letter', 'Details of salaries paid',
                     'Board or shareholders resolution', 'VAT certificate and Corporate Tax certificate', 'Service fee payment'],
                notice='Important: the date on the shareholders resolution and the liquidator appointment letter must match the exact date the application is submitted.'),
        plans=[dict(key='report', name={'ar': 'تقرير التصفية فقط', 'en': 'Report only'}, price=1000, per='year', time={'ar': 'من 2 إلى 16 أسبوعاً', 'en': '2 to 16 weeks'}),
               dict(key='starter', name={'ar': 'باقة البداية', 'en': 'Starter'}, price=9000, per='year', time={'ar': 'من 2 إلى 16 أسبوعاً', 'en': '2 to 16 weeks'}),
               dict(key='50', name={'ar': 'باقة 50', 'en': '50'}, price=12600, per='year', time={'ar': 'من 2 إلى 16 أسبوعاً', 'en': '2 to 16 weeks'})],
        matrix=[
            ({'ar': 'الحد الأقصى لعدد الموظفين', 'en': 'Max. number of employees'}, ['0', '0', '50']),
            ({'ar': 'تقرير التصفية', 'en': 'Liquidation report'}, [Y, Y, Y]),
            ({'ar': 'قرار الشركاء', 'en': 'Shareholders resolution'}, [N, Y, Y]),
            ({'ar': 'تقرير مالي مدقق', 'en': 'Audited financial report'}, [N, Y, Y]),
            ({'ar': 'وكالة رسمية', 'en': 'Power of attorney'}, [N, Y, Y]),
            ({'ar': 'تعيين مصفٍّ', 'en': 'Appointed liquidator'}, [N, Y, Y]),
            ({'ar': 'شهادة التصفية', 'en': 'Liquidation certificate'}, [N, Y, Y]),
            ({'ar': 'نشر إعلان تصفية الشركة', 'en': 'Advertisement of company liquidation'}, [N, Y, Y]),
            ({'ar': 'براءة ذمة الهيئة: إلغاء تسجيل القيمة المضافة وضريبة الشركات', 'en': 'FTA clearance: VAT and Corporate Tax deregistration'}, [N, Y, Y]),
            ({'ar': 'براءة ذمة جمارك دبي', 'en': 'Dubai Customs clearance'}, [N, Y, Y]),
            ({'ar': 'براءة ذمة du / اتصالات', 'en': 'du / Etisalat clearance'}, [N, Y, Y]),
            ({'ar': 'براءة ذمة بريد الإمارات', 'en': 'Emirates Post clearance'}, [N, Y, Y]),
            ({'ar': 'براءة ذمة هيئة كهرباء ومياه دبي وهيئة الطرق والمواصلات', 'en': 'DEWA and RTA clearance'}, [N, Y, Y]),
            ({'ar': 'المساعدة في إغلاق الحساب البنكي', 'en': 'Bank account closure assistance'}, [N, Y, Y]),
            ({'ar': 'شهادتا شطب الشركة وإلغاء الرخصة', 'en': 'Company and licence cancellation certificates'}, [N, Y, Y]),
        ],
    ),
]

PER = {
    'ar': {None: '', 'year': 'تُدفع سنوياً', 'month_year': 'شهرياً، تُدفع سنوياً'},
    'en': {None: '', 'year': 'billed annually', 'month_year': 'per month, paid annually'},
}


def price_txt(n, lang):
    """Plain-text price, for places that cannot show the Dirham symbol (search index, structured data)."""
    s = f'{n:,}'
    return f'{s} درهم' if lang == 'ar' else f'AED {s}'


def plan_highlights(pk, j, lang):
    """What a plan adds, read from the comparison matrix: (intro, [(label, value|None)], total).
    The first plan lists what it includes; each later plan lists what changes from the plan before it."""
    u = PKG_UI[lang]
    rows = []
    for lab, vals in pk.get('matrix', []):
        v = vals[j]
        if v is False or v == '0':
            continue
        if j and vals[j - 1] == v:
            continue
        rows.append((lab[lang], None if v is True else v))
    intro = u['plus'].format(name=pk['plans'][j - 1]['name'][lang]) if j else u['includes']
    return intro, rows


def all_plans(pk, lang):
    """(name, price, per, time) rows for the overview table."""
    if 'subs' in pk:
        return [(s[lang]['name'], s['price'], s['per'], s['time'][lang]) for s in pk['subs']]
    multi = len(pk['plans']) > 1
    return [((pk[lang]['title'] + ' — ' + p['name'][lang]) if multi else p['name'][lang], p['price'], p['per'], p['time'][lang]) for p in pk['plans']]
