from allauth.account.adapter import DefaultAccountAdapter
from django.contrib.sites.shortcuts import get_current_site

from .tasks import send_email_task


class CeleryAccountAdapter(DefaultAccountAdapter):
    def send_mail(self, template_prefix, email, context):
        ctx = {"email": email, "current_site": get_current_site(self.request)}
        ctx.update(context)

        msg = self.render_mail(template_prefix, email, ctx)

        html = None
        for content, mimetype in getattr(msg, "alternatives", []):
            if mimetype == "text/html":
                html = content

        send_email_task.delay_on_commit(
            subject=msg.subject,
            body=msg.body,
            from_email=msg.from_email,
            to=list(msg.to),
            html=html,
        )
