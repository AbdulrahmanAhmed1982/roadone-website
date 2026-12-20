"""Legislative library: the main UAE federal tax laws and decisions, with links to the official texts.

Owner request (20 Dec 2026): a "المكتبة التشريعية" item in the top menu, in every language.
Only law names/numbers already used elsewhere on the site, or listed on the FTA / Ministry of Finance
websites, are included. Links go to the official FTA legislation pages (checked 20 Dec 2026: each
returns the matching category in ar and en) or to the Ministry of Finance PDFs, so the visitor always
gets the current consolidated text from the source. fr/es/de/zh/ru/hi/ur are AI drafts like the rest
of those languages.
"""

PATH = 'legislation/'

# Official sources. '{l}' becomes 'ar' for Arabic pages and 'en' for every other language (FTA has only ar/en).
FTA_ALL = 'https://tax.gov.ae/{l}/legislation.aspx'
LINKS = {
    'fta_proc': 'https://tax.gov.ae/{l}/legislation/federal.tax.procedures.aspx',
    'fta_vat': 'https://tax.gov.ae/{l}/legislation/vat.aspx',
    'fta_excise': 'https://tax.gov.ae/{l}/legislation/excise.tax.aspx',
    'fta_ct': 'https://tax.gov.ae/{l}/legislation/corporate.tax.aspx',
    'mof_topup': 'https://mof.gov.ae/{l}/public-finance/tax/top-up-tax/',
    'mof_einv_244': 'https://mof.gov.ae/wp-content/uploads/2025/10/Ministerial-Decision-No.-244-of-2025-on-the-Implementation-of-the-Electronic-Invoicing-System.pdf',
    'mof_einv_66': 'https://mof.gov.ae/wp-content/uploads/2026/05/Ministerial-Resolution-No.-66-of-2026-Amending-Certain-Provisions-of-Ministerial-Resolution-No.-244-of-2025-Regarding-the-Implementation-of-the-Electronic-Invoicing-System-En-20260514.pdf',
}

# Kinds of instrument (badge text)
KINDS = {
    'law': {'ar': 'مرسوم بقانون اتحادي', 'en': 'Federal Decree-Law', 'fr': 'Décret-loi fédéral', 'es': 'Decreto-ley federal', 'de': 'Bundesgesetzesdekret',
            'zh': '联邦法令', 'ru': 'Федеральный декрет-закон', 'hi': 'संघीय डिक्री-कानून', 'ur': 'وفاقی فرمان بہ قانون'},
    'reg': {'ar': 'لائحة تنفيذية', 'en': 'Executive Regulation', 'fr': "Règlement d'application", 'es': 'Reglamento ejecutivo', 'de': 'Durchführungsverordnung',
            'zh': '实施条例', 'ru': 'Исполнительный регламент', 'hi': 'कार्यकारी विनियम', 'ur': 'انتظامی ضوابط'},
    'cab': {'ar': 'قرار مجلس الوزراء', 'en': 'Cabinet Decision', 'fr': 'Décision du Conseil des ministres', 'es': 'Decisión del Consejo de Ministros', 'de': 'Kabinettsbeschluss',
            'zh': '内阁决定', 'ru': 'Постановление Кабинета министров', 'hi': 'मंत्रिमंडल निर्णय', 'ur': 'کابینہ کا فیصلہ'},
    'min': {'ar': 'قرار وزاري', 'en': 'Ministerial Decision', 'fr': 'Décision ministérielle', 'es': 'Decisión ministerial', 'de': 'Ministerialbeschluss',
            'zh': '部长决定', 'ru': 'Решение министра', 'hi': 'मंत्रिस्तरीय निर्णय', 'ur': 'وزارتی فیصلہ'},
}

# Groups of the library, each with its instruments. 'src' is a key of LINKS.
GROUPS = [
    dict(key='procedures', icon='shield', src='fta_proc', name={
        'ar': 'الإجراءات الضريبية', 'en': 'Tax procedures', 'fr': 'Procédures fiscales', 'es': 'Procedimientos tributarios', 'de': 'Steuerverfahren',
        'zh': '税收程序', 'ru': 'Налоговые процедуры', 'hi': 'कर प्रक्रियाएँ', 'ur': 'ٹیکس طریقۂ کار'},
        items=[
        dict(kind='law', src='fta_proc', t={
            'ar': 'المرسوم بقانون اتحادي رقم 28 لسنة 2022 في شأن الإجراءات الضريبية وتعديلاته',
            'en': 'Federal Decree-Law No. 28 of 2022 on Tax Procedures, as amended',
            'fr': 'Décret-loi fédéral n° 28 de 2022 relatif aux procédures fiscales, tel que modifié',
            'es': 'Decreto-ley federal n.º 28 de 2022 sobre procedimientos tributarios, con sus modificaciones',
            'de': 'Bundesgesetzesdekret Nr. 28 von 2022 über Steuerverfahren, in geänderter Fassung',
            'zh': '2022年第28号联邦法令《税收程序法》（含修订）',
            'ru': 'Федеральный декрет-закон № 28 от 2022 года о налоговых процедурах (с изменениями)',
            'hi': 'कर प्रक्रियाओं पर 2022 का संघीय डिक्री-कानून संख्या 28 (संशोधनों सहित)',
            'ur': 'ٹیکس طریقۂ کار سے متعلق 2022 کا وفاقی فرمان بہ قانون نمبر 28 (ترامیم سمیت)'}, d={
            'ar': 'القواعد العامة لجميع الضرائب الاتحادية: التسجيل، والإقرارات، والسجلات، والتدقيق، والاعتراضات، والغرامات.',
            'en': 'The general rules for all federal taxes: registration, returns, records, audits, objections and penalties.',
            'fr': 'Les règles générales de tous les impôts fédéraux : immatriculation, déclarations, registres, contrôles, réclamations et pénalités.',
            'es': 'Las normas generales de todos los impuestos federales: registro, declaraciones, registros contables, auditorías, recursos y sanciones.',
            'de': 'Die allgemeinen Regeln für alle Bundessteuern: Registrierung, Erklärungen, Aufzeichnungen, Prüfungen, Einsprüche und Strafen.',
            'zh': '适用于所有联邦税的通用规则：登记、申报、记录保存、审计、异议和罚款。',
            'ru': 'Общие правила для всех федеральных налогов: регистрация, декларации, учёт, проверки, возражения и штрафы.',
            'hi': 'सभी संघीय करों के सामान्य नियम: पंजीकरण, रिटर्न, अभिलेख, ऑडिट, आपत्तियाँ और दंड।',
            'ur': 'تمام وفاقی ٹیکسوں کے عمومی قواعد: رجسٹریشن، گوشوارے، ریکارڈ، آڈٹ، اعتراضات اور جرمانے۔'}),
    ]),
    dict(key='vat', icon='receipt', src='fta_vat', name={
        'ar': 'ضريبة القيمة المضافة', 'en': 'Value Added Tax (VAT)', 'fr': 'Taxe sur la valeur ajoutée (TVA)', 'es': 'Impuesto sobre el valor añadido (IVA)',
        'de': 'Mehrwertsteuer (MwSt.)', 'zh': '增值税', 'ru': 'Налог на добавленную стоимость (НДС)', 'hi': 'मूल्य वर्धित कर (VAT)', 'ur': 'ویلیو ایڈڈ ٹیکس (VAT)'},
        items=[
        dict(kind='law', src='fta_vat', t={
            'ar': 'المرسوم بقانون اتحادي رقم 8 لسنة 2017 في شأن ضريبة القيمة المضافة وتعديلاته',
            'en': 'Federal Decree-Law No. 8 of 2017 on Value Added Tax, as amended',
            'fr': 'Décret-loi fédéral n° 8 de 2017 relatif à la TVA, tel que modifié',
            'es': 'Decreto-ley federal n.º 8 de 2017 sobre el IVA, con sus modificaciones',
            'de': 'Bundesgesetzesdekret Nr. 8 von 2017 über die Mehrwertsteuer, in geänderter Fassung',
            'zh': '2017年第8号联邦法令《增值税法》（含修订）',
            'ru': 'Федеральный декрет-закон № 8 от 2017 года о НДС (с изменениями)',
            'hi': 'मूल्य वर्धित कर पर 2017 का संघीय डिक्री-कानून संख्या 8 (संशोधनों सहित)',
            'ur': 'ویلیو ایڈڈ ٹیکس سے متعلق 2017 کا وفاقی فرمان بہ قانون نمبر 8 (ترامیم سمیت)'}, d={
            'ar': 'يطبَّق منذ 1 يناير 2018 بنسبة أساسية 5%، وآخر تعديلاته بالمرسوم بقانون اتحادي رقم 16 لسنة 2025 النافذ من 1 يناير 2026.',
            'en': 'In force since 1 January 2018 at a standard rate of 5%; latest amendments by Federal Decree-Law No. 16 of 2025, effective 1 January 2026.',
            'fr': 'En vigueur depuis le 1er janvier 2018 au taux normal de 5 % ; dernières modifications par le décret-loi fédéral n° 16 de 2025, applicables au 1er janvier 2026.',
            'es': 'Vigente desde el 1 de enero de 2018 con un tipo general del 5 %; últimas modificaciones por el Decreto-ley federal n.º 16 de 2025, aplicables desde el 1 de enero de 2026.',
            'de': 'Seit 1. Januar 2018 in Kraft, Regelsatz 5 %; letzte Änderungen durch Bundesgesetzesdekret Nr. 16 von 2025, gültig ab 1. Januar 2026.',
            'zh': '自2018年1月1日起实施，标准税率5%；最新修订为2025年第16号联邦法令，自2026年1月1日起生效。',
            'ru': 'Действует с 1 января 2018 года, стандартная ставка 5%; последние изменения внесены декретом-законом № 16 от 2025 года, вступили в силу 1 января 2026 года.',
            'hi': '1 जनवरी 2018 से 5% की मानक दर पर लागू; नवीनतम संशोधन 2025 के संघीय डिक्री-कानून संख्या 16 द्वारा, 1 जनवरी 2026 से प्रभावी।',
            'ur': '1 جنوری 2018 سے 5% کی معیاری شرح پر نافذ؛ تازہ ترامیم 2025 کے وفاقی فرمان بہ قانون نمبر 16 کے ذریعے، 1 جنوری 2026 سے مؤثر۔'}),
        dict(kind='reg', src='fta_vat', t={
            'ar': 'اللائحة التنفيذية للمرسوم بقانون اتحادي رقم 8 لسنة 2017 وتعديلاتها',
            'en': 'Executive Regulation of Federal Decree-Law No. 8 of 2017, as amended',
            'fr': "Règlement d'application du décret-loi fédéral n° 8 de 2017, tel que modifié",
            'es': 'Reglamento ejecutivo del Decreto-ley federal n.º 8 de 2017, con sus modificaciones',
            'de': 'Durchführungsverordnung zum Bundesgesetzesdekret Nr. 8 von 2017, in geänderter Fassung',
            'zh': '2017年第8号联邦法令实施条例（含修订）',
            'ru': 'Исполнительный регламент к декрету-закону № 8 от 2017 года (с изменениями)',
            'hi': '2017 के संघीय डिक्री-कानून संख्या 8 का कार्यकारी विनियम (संशोधनों सहित)',
            'ur': '2017 کے وفاقی فرمان بہ قانون نمبر 8 کے انتظامی ضوابط (ترامیم سمیت)'}, d={
            'ar': 'التفاصيل العملية لتطبيق القانون: التوريدات، والفواتير الضريبية، واسترداد ضريبة المدخلات، والحالات الخاصة.',
            'en': 'The practical detail of applying the law: supplies, tax invoices, input tax recovery and special cases.',
            'fr': "Les modalités pratiques d'application : livraisons, factures fiscales, récupération de la TVA d'amont et cas particuliers.",
            'es': 'El detalle práctico de aplicación: entregas, facturas fiscales, recuperación del IVA soportado y casos especiales.',
            'de': 'Die praktischen Einzelheiten: Lieferungen, Steuerrechnungen, Vorsteuerabzug und Sonderfälle.',
            'zh': '法律的具体实施细则：供应、税务发票、进项税抵扣及特殊情形。',
            'ru': 'Практические правила применения закона: поставки, налоговые счета-фактуры, возмещение входного налога и особые случаи.',
            'hi': 'कानून लागू करने का व्यावहारिक विवरण: आपूर्तियाँ, कर बीजक, इनपुट कर वसूली और विशेष मामले।',
            'ur': 'قانون کے اطلاق کی عملی تفصیل: سپلائیز، ٹیکس انوائس، اِن پٹ ٹیکس کی وصولی اور خصوصی صورتیں۔'}),
    ]),
    dict(key='excise', icon='bottle', src='fta_excise', name={
        'ar': 'الضريبة الانتقائية', 'en': 'Excise Tax', 'fr': "Droits d'accise", 'es': 'Impuesto especial', 'de': 'Verbrauchsteuer',
        'zh': '消费税', 'ru': 'Акцизный налог', 'hi': 'उत्पाद शुल्क (एक्साइज़ कर)', 'ur': 'ایکسائز ٹیکس'},
        items=[
        dict(kind='law', src='fta_excise', t={
            'ar': 'المرسوم بقانون اتحادي رقم 7 لسنة 2017 في شأن الضريبة الانتقائية وتعديلاته',
            'en': 'Federal Decree-Law No. 7 of 2017 on Excise Tax, as amended',
            'fr': "Décret-loi fédéral n° 7 de 2017 relatif aux droits d'accise, tel que modifié",
            'es': 'Decreto-ley federal n.º 7 de 2017 sobre el impuesto especial, con sus modificaciones',
            'de': 'Bundesgesetzesdekret Nr. 7 von 2017 über die Verbrauchsteuer, in geänderter Fassung',
            'zh': '2017年第7号联邦法令《消费税法》（含修订）',
            'ru': 'Федеральный декрет-закон № 7 от 2017 года об акцизном налоге (с изменениями)',
            'hi': 'उत्पाद शुल्क पर 2017 का संघीय डिक्री-कानून संख्या 7 (संशोधनों सहित)',
            'ur': 'ایکسائز ٹیکس سے متعلق 2017 کا وفاقی فرمان بہ قانون نمبر 7 (ترامیم سمیت)'}, d={
            'ar': 'يطبَّق منذ 1 أكتوبر 2017 على السلع الانتقائية مثل التبغ ومشروبات الطاقة والمشروبات المحلاة. تجد لائحته التنفيذية وقرارات التطبيق في الصفحة نفسها.',
            'en': 'In force since 1 October 2017 on excise goods such as tobacco, energy drinks and sweetened drinks. Its Executive Regulation and implementing decisions are on the same page.',
            'fr': "En vigueur depuis le 1er octobre 2017 sur les produits soumis à accise (tabac, boissons énergisantes, boissons sucrées). Le règlement d'application figure sur la même page.",
            'es': 'Vigente desde el 1 de octubre de 2017 sobre bienes especiales como tabaco, bebidas energéticas y bebidas azucaradas. Su reglamento ejecutivo está en la misma página.',
            'de': 'Seit 1. Oktober 2017 in Kraft für verbrauchsteuerpflichtige Waren wie Tabak, Energy-Drinks und gesüßte Getränke. Die Durchführungsverordnung steht auf derselben Seite.',
            'zh': '自2017年10月1日起对烟草、能量饮料和含糖饮料等消费税商品实施。其实施条例及相关决定见同一页面。',
            'ru': 'Действует с 1 октября 2017 года для подакцизных товаров: табак, энергетические и сладкие напитки. Исполнительный регламент — на той же странице.',
            'hi': '1 अक्टूबर 2017 से तंबाकू, एनर्जी ड्रिंक और मीठे पेय जैसी वस्तुओं पर लागू। इसका कार्यकारी विनियम उसी पृष्ठ पर है।',
            'ur': '1 اکتوبر 2017 سے تمباکو، انرجی ڈرنکس اور میٹھے مشروبات جیسی اشیا پر نافذ۔ اس کے انتظامی ضوابط اسی صفحے پر ہیں۔'}),
    ]),
    dict(key='ct', icon='building', src='fta_ct', name={
        'ar': 'ضريبة الشركات', 'en': 'Corporate Tax', 'fr': 'Impôt sur les sociétés', 'es': 'Impuesto de sociedades', 'de': 'Körperschaftsteuer',
        'zh': '企业所得税', 'ru': 'Корпоративный налог', 'hi': 'कॉरपोरेट कर', 'ur': 'کارپوریٹ ٹیکس'},
        items=[
        dict(kind='law', src='fta_ct', t={
            'ar': 'المرسوم بقانون اتحادي رقم 47 لسنة 2022 في شأن الضريبة على الشركات والأعمال وتعديلاته',
            'en': 'Federal Decree-Law No. 47 of 2022 on the Taxation of Corporations and Businesses, as amended',
            'fr': "Décret-loi fédéral n° 47 de 2022 relatif à l'imposition des sociétés et des entreprises, tel que modifié",
            'es': 'Decreto-ley federal n.º 47 de 2022 sobre la tributación de sociedades y empresas, con sus modificaciones',
            'de': 'Bundesgesetzesdekret Nr. 47 von 2022 über die Besteuerung von Körperschaften und Unternehmen, in geänderter Fassung',
            'zh': '2022年第47号联邦法令《公司与企业税法》（含修订）',
            'ru': 'Федеральный декрет-закон № 47 от 2022 года о налогообложении корпораций и бизнеса (с изменениями)',
            'hi': 'निगमों और व्यवसायों पर कराधान से संबंधित 2022 का संघीय डिक्री-कानून संख्या 47 (संशोधनों सहित)',
            'ur': 'کارپوریشنز اور کاروبار پر ٹیکس سے متعلق 2022 کا وفاقی فرمان بہ قانون نمبر 47 (ترامیم سمیت)'}, d={
            'ar': 'يطبَّق على السنوات المالية التي تبدأ في أو بعد 1 يونيو 2023. وتجد القرارات الوزارية وقرارات الهيئة المنفذة له في الصفحة نفسها.',
            'en': 'Applies to financial years starting on or after 1 June 2023. The ministerial and FTA decisions that implement it are on the same page.',
            'fr': "S'applique aux exercices ouverts à compter du 1er juin 2023. Les décisions ministérielles et de la FTA d'application figurent sur la même page.",
            'es': 'Se aplica a los ejercicios que comienzan a partir del 1 de junio de 2023. Las decisiones ministeriales y de la FTA que lo desarrollan están en la misma página.',
            'de': 'Gilt für Geschäftsjahre ab dem 1. Juni 2023. Die ministeriellen und FTA-Durchführungsbeschlüsse stehen auf derselben Seite.',
            'zh': '适用于2023年6月1日或之后开始的财政年度。相关部长决定和联邦税务局决定见同一页面。',
            'ru': 'Применяется к финансовым годам, начинающимся 1 июня 2023 года или позже. Решения министерства и FTA о его применении — на той же странице.',
            'hi': '1 जून 2023 या उसके बाद शुरू होने वाले वित्तीय वर्षों पर लागू। इसे लागू करने वाले मंत्रिस्तरीय और FTA निर्णय उसी पृष्ठ पर हैं।',
            'ur': '1 جون 2023 یا اس کے بعد شروع ہونے والے مالی سالوں پر لاگو۔ اس کے نفاذ سے متعلق وزارتی اور FTA فیصلے اسی صفحے پر ہیں۔'}),
        dict(kind='cab', src='fta_ct', t={
            'ar': 'قرار مجلس الوزراء رقم 75 لسنة 2023 في شأن الغرامات الإدارية على مخالفات تطبيق ضريبة الشركات',
            'en': 'Cabinet Decision No. 75 of 2023 on Administrative Penalties for Corporate Tax violations',
            'fr': 'Décision du Conseil des ministres n° 75 de 2023 sur les pénalités administratives en matière d’impôt sur les sociétés',
            'es': 'Decisión del Consejo de Ministros n.º 75 de 2023 sobre sanciones administrativas del impuesto de sociedades',
            'de': 'Kabinettsbeschluss Nr. 75 von 2023 über Verwaltungsstrafen bei Verstößen gegen die Körperschaftsteuer',
            'zh': '2023年第75号内阁决定《企业所得税违规行政处罚》',
            'ru': 'Постановление Кабинета министров № 75 от 2023 года об административных штрафах за нарушения по корпоративному налогу',
            'hi': 'कॉरपोरेट कर उल्लंघनों पर प्रशासनिक दंड संबंधी 2023 का मंत्रिमंडल निर्णय संख्या 75',
            'ur': 'کارپوریٹ ٹیکس کی خلاف ورزیوں پر انتظامی جرمانوں سے متعلق 2023 کا کابینہ فیصلہ نمبر 75'}, d={
            'ar': 'يحدد غرامات التأخر في التسجيل وإلغاء التسجيل وتقديم الإقرارات والسداد وغيرها من مخالفات ضريبة الشركات.',
            'en': 'Sets the penalties for late registration, deregistration, returns, payment and other Corporate Tax violations.',
            'fr': "Fixe les pénalités en cas de retard d'immatriculation, de radiation, de déclaration, de paiement et autres manquements.",
            'es': 'Fija las sanciones por retraso en el registro, la baja, las declaraciones, el pago y otras infracciones.',
            'de': 'Legt die Strafen für verspätete Registrierung, Abmeldung, Erklärungen, Zahlungen und andere Verstöße fest.',
            'zh': '规定逾期登记、注销登记、申报、缴税及其他企业所得税违规行为的罚款。',
            'ru': 'Устанавливает штрафы за просрочку регистрации, снятия с учёта, деклараций, уплаты и другие нарушения.',
            'hi': 'देर से पंजीकरण, पंजीकरण रद्द करने, रिटर्न, भुगतान और अन्य उल्लंघनों के दंड तय करता है।',
            'ur': 'تاخیر سے رجسٹریشن، رجسٹریشن منسوخی، گوشوارے، ادائیگی اور دیگر خلاف ورزیوں کے جرمانے طے کرتا ہے۔'}),
    ]),
    dict(key='topup', icon='globe', src='mof_topup', name={
        'ar': 'الضريبة التكميلية المحلية', 'en': 'Domestic Minimum Top-up Tax', 'fr': 'Impôt complémentaire minimum national', 'es': 'Impuesto complementario mínimo nacional',
        'de': 'Nationale Mindestergänzungssteuer', 'zh': '国内最低补足税', 'ru': 'Внутренний минимальный дополнительный налог', 'hi': 'घरेलू न्यूनतम टॉप-अप कर', 'ur': 'ملکی کم از کم ٹاپ اپ ٹیکس'},
        items=[
        dict(kind='law', src='fta_ct', t={
            'ar': 'المرسوم بقانون اتحادي رقم 60 لسنة 2023 بتعديل بعض أحكام قانون ضريبة الشركات',
            'en': 'Federal Decree-Law No. 60 of 2023 amending certain provisions of the Corporate Tax Law',
            'fr': 'Décret-loi fédéral n° 60 de 2023 modifiant certaines dispositions de la loi sur l’impôt sur les sociétés',
            'es': 'Decreto-ley federal n.º 60 de 2023 que modifica disposiciones de la ley del impuesto de sociedades',
            'de': 'Bundesgesetzesdekret Nr. 60 von 2023 zur Änderung des Körperschaftsteuergesetzes',
            'zh': '2023年第60号联邦法令（修订《企业所得税法》部分条款）',
            'ru': 'Федеральный декрет-закон № 60 от 2023 года об изменении закона о корпоративном налоге',
            'hi': 'कॉरपोरेट कर कानून के कुछ प्रावधानों में संशोधन करने वाला 2023 का संघीय डिक्री-कानून संख्या 60',
            'ur': 'کارپوریٹ ٹیکس قانون کی بعض شقوں میں ترمیم سے متعلق 2023 کا وفاقی فرمان بہ قانون نمبر 60'}, d={
            'ar': 'الأساس القانوني الذي سمح بفرض الضريبة التكميلية على المجموعات متعددة الجنسيات.',
            'en': 'The legal basis that allowed the top-up tax on multinational groups.',
            'fr': "La base juridique de l'impôt complémentaire sur les groupes multinationaux.",
            'es': 'La base legal del impuesto complementario para grupos multinacionales.',
            'de': 'Die Rechtsgrundlage der Ergänzungssteuer für multinationale Gruppen.',
            'zh': '对跨国集团征收补足税的法律依据。',
            'ru': 'Правовая основа дополнительного налога для многонациональных групп.',
            'hi': 'बहुराष्ट्रीय समूहों पर टॉप-अप कर का कानूनी आधार।',
            'ur': 'کثیر القومی گروپوں پر ٹاپ اپ ٹیکس کی قانونی بنیاد۔'}),
        dict(kind='cab', src='mof_topup', t={
            'ar': 'قرار مجلس الوزراء رقم 142 لسنة 2024 في شأن فرض الضريبة التكميلية المحلية الدنيا',
            'en': 'Cabinet Decision No. 142 of 2024 on the Imposition of the Domestic Minimum Top-up Tax',
            'fr': "Décision du Conseil des ministres n° 142 de 2024 sur l'instauration de l'impôt complémentaire minimum national",
            'es': 'Decisión del Consejo de Ministros n.º 142 de 2024 sobre el impuesto complementario mínimo nacional',
            'de': 'Kabinettsbeschluss Nr. 142 von 2024 über die nationale Mindestergänzungssteuer',
            'zh': '2024年第142号内阁决定《征收国内最低补足税》',
            'ru': 'Постановление Кабинета министров № 142 от 2024 года о внутреннем минимальном дополнительном налоге',
            'hi': 'घरेलू न्यूनतम टॉप-अप कर लगाने संबंधी 2024 का मंत्रिमंडल निर्णय संख्या 142',
            'ur': 'ملکی کم از کم ٹاپ اپ ٹیکس کے نفاذ سے متعلق 2024 کا کابینہ فیصلہ نمبر 142'}, d={
            'ar': 'يطبَّق على السنوات المالية التي تبدأ في أو بعد 1 يناير 2025 لمنشآت المجموعات التي تبلغ إيراداتها الموحدة 750 مليون يورو أو أكثر.',
            'en': 'Applies to financial years starting on or after 1 January 2025 for entities of groups with consolidated revenue of EUR 750 million or more.',
            'fr': "S'applique aux exercices ouverts à compter du 1er janvier 2025 pour les groupes dont le chiffre d'affaires consolidé atteint 750 millions d'euros.",
            'es': 'Se aplica a los ejercicios iniciados a partir del 1 de enero de 2025 en grupos con ingresos consolidados de 750 millones de euros o más.',
            'de': 'Gilt für Geschäftsjahre ab dem 1. Januar 2025 bei Gruppen mit konsolidierten Umsätzen ab 750 Mio. Euro.',
            'zh': '适用于2025年1月1日或之后开始的财政年度，对象为合并收入达到7.5亿欧元或以上的集团实体。',
            'ru': 'Применяется к финансовым годам с 1 января 2025 года для групп с консолидированной выручкой от 750 млн евро.',
            'hi': '1 जनवरी 2025 या बाद से शुरू वित्तीय वर्षों पर, 75 करोड़ यूरो या अधिक समेकित राजस्व वाले समूहों की इकाइयों पर लागू।',
            'ur': '1 جنوری 2025 یا بعد سے شروع ہونے والے مالی سالوں پر، 75 کروڑ یورو یا زائد مجموعی آمدنی والے گروپوں کی اکائیوں پر لاگو۔'}),
    ]),
    dict(key='einv', icon='invoice', src='mof_einv_244', name={
        'ar': 'الفوترة الإلكترونية', 'en': 'E-invoicing', 'fr': 'Facturation électronique', 'es': 'Facturación electrónica', 'de': 'E-Rechnung',
        'zh': '电子发票', 'ru': 'Электронные счета-фактуры', 'hi': 'ई-इनवॉइसिंग', 'ur': 'ای-انوائسنگ'},
        items=[
        dict(kind='min', src='mof_einv_244', pdf=True, t={
            'ar': 'القرار الوزاري رقم 244 لسنة 2025 في شأن تطبيق منظومة الفوترة الإلكترونية',
            'en': 'Ministerial Decision No. 244 of 2025 on the Implementation of the Electronic Invoicing System',
            'fr': 'Décision ministérielle n° 244 de 2025 sur la mise en œuvre du système de facturation électronique',
            'es': 'Decisión ministerial n.º 244 de 2025 sobre la implantación del sistema de facturación electrónica',
            'de': 'Ministerialbeschluss Nr. 244 von 2025 zur Einführung des E-Rechnungssystems',
            'zh': '2025年第244号部长决定《电子发票系统实施》',
            'ru': 'Решение министра № 244 от 2025 года о внедрении системы электронных счетов-фактур',
            'hi': 'ई-इनवॉइसिंग प्रणाली लागू करने संबंधी 2025 का मंत्रिस्तरीय निर्णय संख्या 244',
            'ur': 'ای-انوائسنگ نظام کے نفاذ سے متعلق 2025 کا وزارتی فیصلہ نمبر 244'}, d={
            'ar': 'يحدد نطاق الفوترة الإلكترونية ومراحل تطبيقها على الأعمال.',
            'en': 'Sets the scope of e-invoicing and the phases in which businesses must apply it.',
            'fr': 'Définit le champ de la facturation électronique et ses phases de mise en œuvre.',
            'es': 'Define el alcance de la facturación electrónica y sus fases de aplicación.',
            'de': 'Legt den Anwendungsbereich der E-Rechnung und die Einführungsphasen fest.',
            'zh': '规定电子发票的适用范围及企业实施阶段。',
            'ru': 'Определяет сферу применения электронных счетов и этапы их внедрения.',
            'hi': 'ई-इनवॉइसिंग का दायरा और व्यवसायों के लिए इसके चरण तय करता है।',
            'ur': 'ای-انوائسنگ کا دائرہ اور کاروباروں کے لیے اس کے مراحل طے کرتا ہے۔'}),
        dict(kind='min', src='mof_einv_66', pdf=True, t={
            'ar': 'القرار الوزاري رقم 66 لسنة 2026 بتعديل بعض أحكام القرار الوزاري رقم 244 لسنة 2025',
            'en': 'Ministerial Decision No. 66 of 2026 amending Ministerial Decision No. 244 of 2025',
            'fr': 'Décision ministérielle n° 66 de 2026 modifiant la décision n° 244 de 2025',
            'es': 'Decisión ministerial n.º 66 de 2026 que modifica la decisión n.º 244 de 2025',
            'de': 'Ministerialbeschluss Nr. 66 von 2026 zur Änderung des Beschlusses Nr. 244 von 2025',
            'zh': '2026年第66号部长决定（修订2025年第244号部长决定）',
            'ru': 'Решение министра № 66 от 2026 года об изменении решения № 244 от 2025 года',
            'hi': '2025 के मंत्रिस्तरीय निर्णय संख्या 244 में संशोधन करने वाला 2026 का निर्णय संख्या 66',
            'ur': '2025 کے وزارتی فیصلہ نمبر 244 میں ترمیم سے متعلق 2026 کا فیصلہ نمبر 66'}, d={
            'ar': 'عدّل المواعيد: تعيين مزود الخدمة المعتمد بحلول 30 أكتوبر 2026 والتطبيق الإلزامي من 1 يناير 2027 للأعمال بإيرادات 50 مليون درهم فأكثر.',
            'en': 'Updated the timeline: appoint an accredited service provider by 30 October 2026 and apply e-invoicing from 1 January 2027 for businesses with revenue of AED 50 million or more.',
            'fr': "A mis à jour le calendrier : désigner un prestataire agréé avant le 30 octobre 2026 et appliquer la facturation électronique dès le 1er janvier 2027 pour les entreprises de 50 millions AED de chiffre d'affaires ou plus.",
            'es': 'Actualizó el calendario: designar un proveedor acreditado antes del 30 de octubre de 2026 y aplicar la facturación electrónica desde el 1 de enero de 2027 para empresas con ingresos de 50 millones AED o más.',
            'de': 'Aktualisierter Zeitplan: akkreditierten Dienstleister bis 30. Oktober 2026 bestellen, E-Rechnung ab 1. Januar 2027 für Unternehmen mit 50 Mio. AED Umsatz oder mehr.',
            'zh': '更新了时间表：收入5000万迪拉姆及以上的企业须在2026年10月30日前指定认证服务提供商，并自2027年1月1日起实施电子发票。',
            'ru': 'Обновил сроки: назначить аккредитованного провайдера до 30 октября 2026 года и применять электронные счета с 1 января 2027 года для компаний с выручкой от 50 млн AED.',
            'hi': 'समय-सीमा अद्यतन की: 50 मिलियन AED या अधिक राजस्व वाले व्यवसाय 30 अक्टूबर 2026 तक मान्यता प्राप्त सेवा प्रदाता नियुक्त करें और 1 जनवरी 2027 से ई-इनवॉइसिंग लागू करें।',
            'ur': 'ٹائم لائن تبدیل کی: 5 کروڑ AED یا زائد آمدنی والے کاروبار 30 اکتوبر 2026 تک منظور شدہ سروس فراہم کنندہ مقرر کریں اور 1 جنوری 2027 سے ای-انوائسنگ نافذ کریں۔'}),
    ]),
]

UI = {
    'ar': dict(nav='المكتبة التشريعية', h1='المكتبة التشريعية',
               lead='أهم القوانين والقرارات الضريبية الاتحادية في الإمارات، مرتبة حسب نوع الضريبة، مع رابط مباشر للنص الرسمي المحدَّث لدى الجهة المصدرة.',
               title='المكتبة التشريعية للضرائب في الإمارات | روود ون', desc='القوانين والقرارات الضريبية الاتحادية في الإمارات: الإجراءات الضريبية، وضريبة القيمة المضافة، والضريبة الانتقائية، وضريبة الشركات، والضريبة التكميلية، والفوترة الإلكترونية، مع روابط النصوص الرسمية.',
               open='النص الرسمي', pdf='PDF، بالإنجليزية', all_h='كل التشريعات لدى الهيئة الاتحادية للضرائب', all_p='تنشر الهيئة كل القوانين واللوائح والقرارات والأدلة بنسخها المحدّثة. استخدم البحث والتصفية في موقعها للوصول إلى أي وثيقة.',
               all_btn='فتح صفحة التشريعات', contents='المحتويات',
               note='هذه الصفحة دليل للوصول إلى المصادر الرسمية، وليست بديلاً عن النص الرسمي أو عن استشارة مختصة. النسخة المعتمدة هي المنشورة لدى الهيئة الاتحادية للضرائب ووزارة المالية.',
               reviewed='آخر مراجعة: 20 ديسمبر 2026'),
    'en': dict(nav='Legislative library', h1='Legislative library',
               lead='The main federal tax laws and decisions in the UAE, grouped by tax, with a direct link to the current official text from the issuing authority.',
               title='UAE tax legislative library | Road One', desc='UAE federal tax laws and decisions: Tax Procedures, VAT, Excise Tax, Corporate Tax, Top-up Tax and e-invoicing, with links to the official texts.',
               open='Official text', pdf='PDF', all_h='All legislation at the Federal Tax Authority', all_p='The FTA publishes every law, regulation, decision and guide in its current version. Use the search and filters on its website to reach any document.',
               all_btn='Open the legislation page', contents='Contents',
               note='This page is a guide to the official sources. It does not replace the official text or professional advice. The authoritative versions are those published by the Federal Tax Authority and the Ministry of Finance.',
               reviewed='Last reviewed: 20 December 2026'),
    'fr': dict(nav='Bibliothèque juridique', h1='Bibliothèque juridique',
               lead='Les principales lois et décisions fiscales fédérales des EAU, classées par impôt, avec un lien direct vers le texte officiel en vigueur.',
               title='Bibliothèque juridique fiscale des EAU | Road One', desc='Lois et décisions fiscales fédérales des EAU : procédures fiscales, TVA, accises, impôt sur les sociétés, impôt complémentaire et facturation électronique, avec liens vers les textes officiels.',
               open='Texte officiel', pdf='PDF, en anglais', all_h="Toute la législation sur le site de l'Autorité fédérale des impôts", all_p="La FTA publie toutes les lois, règlements, décisions et guides dans leur version à jour (en arabe et en anglais).",
               all_btn='Ouvrir la page législation', contents='Sommaire',
               note="Cette page oriente vers les sources officielles et ne remplace ni le texte officiel ni un conseil professionnel. Les textes officiels sont publiés en arabe et en anglais par la FTA et le ministère des Finances.",
               reviewed='Dernière vérification : 20 décembre 2026'),
    'es': dict(nav='Biblioteca legislativa', h1='Biblioteca legislativa',
               lead='Las principales leyes y decisiones fiscales federales de los EAU, ordenadas por impuesto, con enlace directo al texto oficial vigente.',
               title='Biblioteca legislativa fiscal de los EAU | Road One', desc='Leyes y decisiones fiscales federales de los EAU: procedimientos, IVA, impuesto especial, impuesto de sociedades, impuesto complementario y facturación electrónica, con enlaces a los textos oficiales.',
               open='Texto oficial', pdf='PDF, en inglés', all_h='Toda la legislación en la Autoridad Federal Tributaria', all_p='La FTA publica todas las leyes, reglamentos, decisiones y guías en su versión vigente (en árabe e inglés).',
               all_btn='Abrir la página de legislación', contents='Contenido',
               note='Esta página orienta hacia las fuentes oficiales y no sustituye al texto oficial ni a un asesoramiento profesional. Los textos oficiales los publican en árabe e inglés la FTA y el Ministerio de Finanzas.',
               reviewed='Última revisión: 20 de diciembre de 2026'),
    'de': dict(nav='Gesetzesbibliothek', h1='Gesetzesbibliothek',
               lead='Die wichtigsten Steuergesetze und -beschlüsse der VAE, nach Steuerart geordnet, mit direktem Link zum aktuellen amtlichen Text.',
               title='Steuer-Gesetzesbibliothek der VAE | Road One', desc='Steuergesetze und Beschlüsse der VAE: Steuerverfahren, Mehrwertsteuer, Verbrauchsteuer, Körperschaftsteuer, Ergänzungssteuer und E-Rechnung, mit Links zu den amtlichen Texten.',
               open='Amtlicher Text', pdf='PDF, Englisch', all_h='Alle Rechtsvorschriften bei der Bundessteuerbehörde', all_p='Die FTA veröffentlicht alle Gesetze, Verordnungen, Beschlüsse und Leitfäden in der aktuellen Fassung (Arabisch und Englisch).',
               all_btn='Gesetzesseite öffnen', contents='Inhalt',
               note='Diese Seite führt zu den amtlichen Quellen und ersetzt weder den amtlichen Text noch eine fachliche Beratung. Maßgeblich sind die von FTA und Finanzministerium auf Arabisch und Englisch veröffentlichten Fassungen.',
               reviewed='Zuletzt geprüft: 20. Dezember 2026'),
    'zh': dict(nav='税法文库', h1='税法文库',
               lead='阿联酋主要联邦税收法律和决定，按税种分类，并直接链接到发布机构的现行官方文本。',
               title='阿联酋税法文库 | Road One', desc='阿联酋联邦税收法律和决定：税收程序、增值税、消费税、企业所得税、补足税和电子发票，附官方文本链接。',
               open='官方文本', pdf='PDF，英文', all_h='联邦税务局的全部法规', all_p='联邦税务局以阿拉伯语和英语发布所有法律、条例、决定和指南的现行版本。',
               all_btn='打开法规页面', contents='目录',
               note='本页仅指引官方来源，不能替代官方文本或专业意见。以联邦税务局和财政部以阿拉伯语和英语发布的版本为准。',
               reviewed='最后核对：2026年12月20日'),
    'ru': dict(nav='Законодательство', h1='Библиотека законодательства',
               lead='Основные федеральные налоговые законы и решения ОАЭ по видам налогов, с прямой ссылкой на действующий официальный текст.',
               title='Налоговое законодательство ОАЭ | Road One', desc='Федеральные налоговые законы и решения ОАЭ: налоговые процедуры, НДС, акциз, корпоративный налог, дополнительный налог и электронные счета, со ссылками на официальные тексты.',
               open='Официальный текст', pdf='PDF, на английском', all_h='Всё законодательство на сайте Федеральной налоговой службы', all_p='FTA публикует все законы, регламенты, решения и руководства в действующей редакции (на арабском и английском).',
               all_btn='Открыть страницу законодательства', contents='Содержание',
               note='Эта страница указывает на официальные источники и не заменяет официальный текст или профессиональную консультацию. Официальные редакции публикуют FTA и Министерство финансов на арабском и английском.',
               reviewed='Последняя проверка: 20 декабря 2026 г.'),
    'hi': dict(nav='विधायी पुस्तकालय', h1='विधायी पुस्तकालय',
               lead='यूएई के प्रमुख संघीय कर कानून और निर्णय, कर के प्रकार के अनुसार, जारीकर्ता प्राधिकरण के वर्तमान आधिकारिक पाठ के सीधे लिंक के साथ।',
               title='यूएई कर विधायी पुस्तकालय | Road One', desc='यूएई के संघीय कर कानून और निर्णय: कर प्रक्रियाएँ, VAT, उत्पाद शुल्क, कॉरपोरेट कर, टॉप-अप कर और ई-इनवॉइसिंग, आधिकारिक पाठों के लिंक सहित।',
               open='आधिकारिक पाठ', pdf='PDF, अंग्रेज़ी', all_h='संघीय कर प्राधिकरण पर सभी विधान', all_p='FTA सभी कानून, विनियम, निर्णय और मार्गदर्शिकाएँ वर्तमान संस्करण में (अरबी और अंग्रेज़ी में) प्रकाशित करता है।',
               all_btn='विधान पृष्ठ खोलें', contents='विषय-सूची',
               note='यह पृष्ठ केवल आधिकारिक स्रोतों तक मार्गदर्शन करता है, यह आधिकारिक पाठ या पेशेवर सलाह का विकल्प नहीं है। मान्य संस्करण FTA और वित्त मंत्रालय द्वारा अरबी और अंग्रेज़ी में प्रकाशित हैं।',
               reviewed='अंतिम समीक्षा: 20 दिसंबर 2026'),
    'ur': dict(nav='قانونی لائبریری', h1='قانونی لائبریری',
               lead='متحدہ عرب امارات کے اہم وفاقی ٹیکس قوانین اور فیصلے، ٹیکس کی قسم کے لحاظ سے، جاری کرنے والے ادارے کے موجودہ سرکاری متن کے براہِ راست لنک کے ساتھ۔',
               title='امارات کی ٹیکس قانونی لائبریری | Road One', desc='امارات کے وفاقی ٹیکس قوانین اور فیصلے: ٹیکس طریقۂ کار، VAT، ایکسائز، کارپوریٹ ٹیکس، ٹاپ اپ ٹیکس اور ای-انوائسنگ، سرکاری متن کے لنکس کے ساتھ۔',
               open='سرکاری متن', pdf='PDF، انگریزی', all_h='وفاقی ٹیکس اتھارٹی پر تمام قانون سازی', all_p='FTA تمام قوانین، ضوابط، فیصلے اور رہنما کتابچے تازہ ترین صورت میں (عربی اور انگریزی میں) شائع کرتی ہے۔',
               all_btn='قانون سازی کا صفحہ کھولیں', contents='فہرست',
               note='یہ صفحہ صرف سرکاری ذرائع کی طرف رہنمائی کرتا ہے اور سرکاری متن یا پیشہ ورانہ مشورے کا متبادل نہیں۔ مستند نسخے FTA اور وزارتِ خزانہ کی جانب سے عربی اور انگریزی میں شائع شدہ ہیں۔',
               reviewed='آخری جائزہ: 20 دسمبر 2026'),
}


def link(key, lang):
    return LINKS[key].replace('{l}', 'ar' if lang == 'ar' else 'en')


def fta_all(lang):
    return FTA_ALL.replace('{l}', 'ar' if lang == 'ar' else 'en')
