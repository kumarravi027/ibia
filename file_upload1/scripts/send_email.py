#from django.core.mail import send_mail
#from django.conf import settings

import csv
import os
import logging
from django.core.management.base import BaseCommand
from django.core.mail import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from django.conf import settings

# Set up logger
logger = logging.getLogger(__name__)


from file_upload1.models import Study

'''
def run():
'''
def run():
    #file = open('bulk_uploads/samples_master_Histo_May_10_2024.csv')
    #file = open('')
    #read_file=csv.reader(file)

    all_records = Study.objects.all().values().filter(db_status='D',reviewer_status='NA')

    for record in all_records:
        print(record['id'],record['study_id'],record['created'])

        '''
        try:
            email_to=['arun.sharma@ibdc.rcb.res.in','mayuri.jain@ibdc.rcb.res.in']
            email_cc='ibiasupport@ibdc.rcb.res.in'
            message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
    To: To Person <"""+", ".join(email_to)+""">
    Cc: CC Person <"""+email_cc+""">
    MIME-Version: 1.0
    Content-type: text/html
    Subject: Admin Master Entry from user:"""+email_cc+"""

    Dear IBIA Review Committee member,
    <br/>
    <p>This is an automatically generated email.</p>

    <p>The following Study Accessions are waiting for your decision for a long time.</p>

    <p>Please review these Study Accessions and take decision regarding their Approval/Rejection at .</p>

    <p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
    <p>Regards</p>
    <p>Team IBIA</p>
    <p>Indian Biological Data Centre </p>

    """
            send_mail(
                'A polite reminder to review the studies submitted on IBIA',
                message,
                settings.DEFAULT_FROM_EMAIL,
                ['arun.sharma@ibdc.rcb.res.in'],
                fail_silently=False,
            )
            logger.info('Email sent successfully')
        except Exception as e:
            logger.error(f'Error sending email: {e}', exc_info=True)
            raise e
        '''

#class Command(BaseCommand):
    help = 'Send a test email with MIME content'

def handle(self, *args, **kwargs):
        try:
            # Create the root message
            msg = MIMEMultipart('mixed')
            msg['Subject'] = 'Test Email with MIME Content'
            msg['From'] = settings.DEFAULT_FROM_EMAIL
            msg['To'] = 'arun.sharma@ibdc.rcb.res.in'

            # Create the body of the message (a plain-text and an HTML version)
            text = "This is a test email with MIME content."
            html = """\
            <html>
              <head></head>
              <body>
                <p>This is a test email with MIME content.<br>
                   Here is an <b>example</b> of HTML content.
                </p>
              </body>
            </html>
            """

            # Record the MIME types of both parts - text/plain and text/html.
            part1 = MIMEText(text, 'plain')
            part2 = MIMEText(html, 'html')

            # Attach parts into message container.
            msg.attach(part1)
            msg.attach(part2)

            # Attach a file
            file_path = 'path/to/your/file.txt'
            if os.path.isfile(file_path):
                with open(file_path, 'rb') as f:
                    file_attachment = MIMEApplication(f.read(), Name=os.path.basename(file_path))
                    file_attachment['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                    msg.attach(file_attachment)

            # Send the email
            email = EmailMessage(msg['Subject'], msg.as_string(), msg['From'], [msg['To']])
            email.content_subtype = 'html'  # Main content is now text/html
            email.send()

            self.stdout.write(self.style.SUCCESS('Email sent successfully'))
        except Exception as e:
            logger.error(f'Error sending email: {e}', exc_info=True)
            self.stderr.write(self.style.ERROR(f'Error sending email: {e}'))
            raise e

'''
        smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.ehlo()
        smtpserver.login('ibiasupport@ibdc.rcb.res.in', 'ibia@2024#')
        #    print("email")
        #username = SimpleLazyObject(request.user)
        username = SimpleLazyObject(10)
        email_to=['arun.sharma@ibdc.rcb.res.in','mayuri.jain@ibdc.rcb.res.in']
        #email_cc=request.user.email
        email_cc='arun.sharma@ibdc.rcb.res.in'
        message = """From: IBDC Support <ibiasupport@ibdc.rcb.res.in>
    To: To Person <"""+", ".join(email_to)+""">
    Cc: CC Person <"""+email_cc+""">
    MIME-Version: 1.0
    Content-type: text/html
    Subject: Admin Master Entry from user:"""+email_cc+"""

    Dear Admin,
    <br/>
    <p>This is an automatically generated email.</p>

    <p>Please Process the request</p>

    <p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
    <p>Regards</p>
    <p>Team IBIA</p>
    <p>Indian Biological Data Centre </p>

    """

        print(message)
        smtpserver.sendmail(email_from, email_to + [email_cc], message)
        smtpserver.close()
        print("mail send")

        ###InstrumentType.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=record[0]),Equipment_Name=record[1],Equipment_Type=record[2],Manufacturer=record[3],Model=record[4],status="Approved",user_id=1)## For instruments list update
'''
