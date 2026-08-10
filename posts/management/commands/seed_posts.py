import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from posts.models import TelegramPost


class Command(BaseCommand):
    help = "Seed the database with sample Telegram posts for testing API."

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=10,
            help='Number of sample posts to generate (default: 10)'
        )

    def handle(self, *args, **options):
        count = options['count']
        self.stdout.write(f"Generating {count} sample Telegram posts...")

        sample_texts = [
            "🚀 اخبار جدید فناوری: فریم‌ورک‌های وب مدرن روند توسعه نرم‌افزار را سریع‌تر کرده‌اند.",
            "📊 گزارش آماری جدید منتشر شد. برای مشاهده جزئیات بیشتر به سایت مراجعه کنید.",
            "💡 نکته برنامه‌نویسی: همیشه سعی کنید کدهای خود را با معماری Clean بنویسید.",
            "🔥 تخفیف ویژه دوره توسعه وب و پایتون فقط تا پایان همین هفته اعتبار دارد.",
            "📌 اطلاعیه مهم: سرورهای اصلی امشب از ساعت ۲ تا ۴ بامداد به‌روزرسانی خواهند شد."
        ]

        # محاسبه بالاترین message_id موجود برای جلوگیری از خطای یونیک بودن
        last_post = TelegramPost.objects.order_by('-message_id').first()
        start_id = (last_post.message_id + 1) if last_post else 1000

        posts_to_create = []
        for i in range(count):
            msg_id = start_id + i
            text = random.choice(sample_texts)
            # ایجاد تاریخ‌های انتشار متفاوت (چند ساعت فاصله از یکدیگر)
            pub_date = timezone.now() - timezone.timedelta(hours=i * 3)

            posts_to_create.append(
                TelegramPost(
                    message_id=msg_id,
                    text=f"{text}\n\n#پست_تست_{msg_id}",
                    media_url="https://via.placeholder.com/600x400" if i % 2 == 0 else None,
                    date_published=pub_date
                )
            )

        # ذخیره‌سازی یک‌باره در دیتابیس (Bulk Create)
        TelegramPost.objects.bulk_create(posts_to_create, ignore_conflicts=True)

        self.stdout.write(
            self.style.SUCCESS(f"Successfully generated {count} sample Telegram posts!")
        )