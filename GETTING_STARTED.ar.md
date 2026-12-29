<div dir="rtl">

# البدء باستخدام RMT

[English](GETTING_STARTED.md) · **العربية**

## ما هو RMT؟

RMT طبقة أمان للإجراءات المهمة، وخصوصًا تلك التي يتخذها وكلاء الذكاء الاصطناعي.
يفحص RMT كل إجراء قبل تنفيذه. وإذا كان الإجراء ينطوي على مخاطرة، يعلّقه إلى أن
يوافق عليه شخص. وبعد التنفيذ، يتحقق RMT من النتيجة ويحتفظ بسجل لما جرى.

## لماذا تستخدمه؟

- **تظل الإجراءات الخطرة معلّقة حتى توافق عليها.** تنتظر هذه الإجراءات موافقة شخص قبل تنفيذها.
- **يحصل الوكيل على الصلاحية التي يحتاجها فقط.** يغطي الإذن إجراءً واحدًا على هدف واحد، ويُستخدم مرة واحدة وتنتهي صلاحيته.
- **ترى ما حدث فعلًا.** يتحقق RMT من النتيجة بعد تنفيذ الإجراء. وإذا تعذّر التحقق، يظهر ذلك بوضوح في السجل.
- **لديك سجل كامل.** تُحفظ الخطوات وتُربط ببعضها لتعرف من فعل ماذا، ولماذا، وهل نجح الإجراء.

صُمّم RMT للإجراءات المهمة التي تحدث من حين إلى آخر، مثل إصدار نسخة جديدة أو
نشرها أو إعادة تشغيل خدمة أو إجراء دفعة. وهو مخصص لهذا النوع من الإجراءات
المتفرقة، لا لآلاف الإجراءات كل ثانية.

## جرّبه خلال دقائق

ستشغّل RMT على جهازك، ثم تراقب وكيلًا تجريبيًا يطلب إنشاء وسم Git وحذفه.
يفحص RMT كل طلب، ويعلّق الطلبات الخطرة بانتظار موافقتك، ويعرض لك النتيجة.
تجري التجربة كلها على جهازك.

### الخيار أ: باستخدام Docker (الأسهل)

تحتاج إلى [Git](https://git-scm.com/downloads) و[Docker Desktop](https://www.docker.com/products/docker-desktop/) أو Podman.

1. نزّل RMT:
   ```bash
   git clone https://github.com/rajab2030/rmt-platform.git
   cd rmt-platform
   ```
2. شغّل RMT:
   ```bash
   docker compose up --build -d
   ```
3. شغّل الوكيل التجريبي:
   ```bash
   docker compose run --rm showcase
   ```
   عندما تظهر عبارة **"Press Enter to approve"**، تكون أنت من يوافق على الطلب.
   اضغط Enter خلال 5 دقائق، وإلا انتهت صلاحية الطلب.
4. افتح مركز التحكم على <http://localhost:5173>، ثم انقر على **Governed Ops**
   لترى سجل ما حدث. عندما يطلب منك رمز وصول، أدخل `rmt-demo-token`.
5. عند الانتهاء:
   ```bash
   docker compose down
   ```

يجعل Docker بدء التجربة أسهل. ويمكنك تشغيل التجربة نفسها من دونه باتباع الخيار ب.

### الخيار ب: بدون Docker

تحتاج إلى Git وPython 3.12. يمكنك التحقق باستخدام `python3 --version`.
هذه الأوامر مخصّصة لنظامَي macOS وLinux.

1. نزّل RMT وثبّت متطلباته:
   ```bash
   git clone https://github.com/rajab2030/rmt-platform.git
   cd rmt-platform/projects/homelab-control-center/backend
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.lock.txt
   ```
2. أنشئ مستودع Git مؤقتًا كي يستخدمه المثال:
   ```bash
   mkdir -p /tmp/rmt-demo-repo
   git -C /tmp/rmt-demo-repo init -q
   git -C /tmp/rmt-demo-repo -c user.email=demo@example.com -c user.name=Demo \
       commit -q --allow-empty -m init
   ```
3. شغّل RMT واترك نافذة الطرفية هذه مفتوحة:
   ```bash
   RMT_RUNTIME_ENGINE=simulation \
   RMT_OPERATOR_TOKENS=demo:rmt-demo-token \
   RMT_AGENT_ENABLED=true \
   RMT_AGENT_GIT_REPO_PATH=/tmp/rmt-demo-repo \
   .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
4. في نافذة طرفية **ثانية**، شغّل الوكيل التجريبي من مجلد `rmt-platform`:
   ```bash
   cd tools/rmt-showcase-agent
   RMT_URL=http://127.0.0.1:8000 RMT_TOKEN=rmt-demo-token python3 rmt_showcase.py
   ```
   اضغط Enter حين يطلب منك الموافقة.
5. عند الانتهاء، اضغط `Ctrl+C` في نافذة الطرفية الأولى.

## ماذا حدث في التجربة؟

1. **إذن:** حصل الوكيل على إذن بإنشاء وسم محدد.
2. **معاينة:** عرض RMT كيف سيتعامل مع الطلب قبل حدوث أي شيء.
3. **تعليق:** علّق RMT الطلب حتى وافقت عليه.
4. **رفض:** حاول الوكيل إعادة استخدام الإذن لغرض آخر، فرفض RMT ذلك.
5. **نتيجة:** بعد الموافقة، نفّذ RMT الإجراء وتحقق من النتيجة وسجّلها.

## الخطوة التالية

- **اطرح سؤالًا أو شارك ملاحظاتك:**
  [مناقشات GitHub](https://github.com/rajab2030/rmt-platform/discussions)
- **ساهم في المشروع:** أخبرنا بالخطوة التي لم تكن واضحة، أو اختر
  [مسألة مناسبة للمبتدئين](https://github.com/rajab2030/rmt-platform/contribute).
- **اربط وكيلك الخاص:** [دليل واجهة الوكلاء](docs/operations/AGENT_API.md)
- **تعرّف على ضمانات RMT وحدودها:** [الضمانات والحدود](docs/RMT_GUARANTEES.md)

## ملاحظات مفيدة

- تستخدم هذه التجربة رمز وصول تجريبيًا واحدًا، لذا توافق بنفسك على طلبات وكيلك.
  وفي الاستخدام الفعلي يمكن أن يتولى هذه الأدوار أشخاص مختلفون.
- تعرض صفحة **Containers** في مركز التحكم الرسالة «Failed to fetch
  containers» أثناء التجربة. هذا متوقع لأن التجربة لا تمنح RMT صلاحية الوصول
  إلى Docker.
- استخدم الرمز التجريبي لهذه التجربة فقط. احتفظ برموز الوصول الفعلية للاستخدام
  خارجها.

</div>
