import csv
import os
import logging
import pytz
from django.core.management.base import BaseCommand
from django.core.mail import EmailMessage, send_mail
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from django.conf import settings
from datetime import datetime, date, timedelta

from django.utils import timezone

timezone.activate('Asia/Kolkata')

#from django.core.mail import send_mail
#from django.conf import settings

# Set up logger
logger = logging.getLogger(__name__)


from file_upload1.models import Study

def run():
    #file = open('bulk_uploads/samples_master_Histo_May_10_2024.csv')
    #file = open('')
    #read_file=csv.reader(file)

    # Define the Asia/Kolkata timezone
    kolkata_tz = pytz.timezone('Asia/Kolkata')

    # Calculate the date one month ago
    one_month_ago = timezone.now().astimezone(kolkata_tz) - timedelta(days=30)  # Adjust if you want exact months
    #print(one_month_ago)

    all_records = Study.objects.all().values().filter(db_status='D', reviewer_status='A', submitter_status='NS', modified__lt=one_month_ago)

    #print(all_records)

    tbl_studies = ''

    if len(all_records) >= 1:
       tbl_studies = '<table border=1px;>'
       tbl_studies = tbl_studies + '<tr bgcolor="orange"><td align="center"><b>Sr.No.</b></td><td align="center"><b>Study Accession</b></td><td align="center"><b>Access Licence Type</b></td><td align="center"><b>Submission Date</b></td><td align="center"><b>Approved by IBIA On</b></td><td align="center"><b>Release Date</b></td></tr>'
       sr_no = 1
       for record in all_records:
           #print(record['id'],record['study_id'],record['created'],record['release_date'])
           licence_typ = record['licence_type']
           if licence_typ == 'OA':
               licence_typ = 'Open Access'
           elif licence_typ == 'MA':
                licence_typ = 'Managed Access'

           sub_date = datetime.fromisoformat(str(record['created']))
           sub_date = sub_date.strftime("%Y-%m-%d")

           approval_date = datetime.fromisoformat(str(record['modified']))
           approval_date = approval_date.strftime("%Y-%m-%d")

           '''
           dos = datetime.date(record['created'])
           today = date.today()
           days_dif = today - dos
           print(days_dif)
           '''

           tbl_studies = tbl_studies + '<tr><td align="center">' + str(sr_no) + '</td><td align="center">' + record['study_id'] + '</td><td align="center">' + licence_typ + '</td><td align="center">' + str(sub_date) + '</td><td align="center">' + str(approval_date) + '</td><td align="center">' + str(record['release_date']) + '</td></tr>'
           sr_no = sr_no + 1
       tbl_studies = tbl_studies + '</table>'

       try:
            # Create the root message
            subject = 'Urgent: A polite reminder to complete Study submission at IBIA'
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = 'arun.sharma@ibdc.rcb.res.in'

            # Create the body of the message (a plain-text and an HTML version)
            #text = "Dear IBIA Review Committee member,"
            html_content = """\

                <p>Dear IBIA User,<br></p>
                <p>This is an automatically generated email.<br>
                </p>

                <p>The following Study Accessions are partially submitted on Indian Biological Images Archive (IBIA): </p><br>

                """+tbl_studies+"""

                <p>Please explore these Study Accessions and complete your submission as soon as possible.<br>
                <br>To check the overall upload status, please follow the link https://ibdc.dbtindia.gov.in/ibia/file_upload1/data_upload_stat</p>

                <p>For any further assistance kindly contact us at: ibiasupport[at]ibdc.rcb.res.in</p>
                <p>Regards</p>
                <p><b>Team IBIA</b></p>
                <p><b>Indian Biological Data Centre</b> </p>

            """

            # Record the MIME types of both parts - text/plain and text/html.
            #part1 = MIMEText(text, 'plain')
            #part2 = MIMEText(html, 'html')

            # Attach parts into message container.
            #msg.attach(part1)
            #msg.attach(part2)

            '''
            # Attach a file
            file_path = 'path/to/your/file.txt'
            if os.path.isfile(file_path):
                with open(file_path, 'rb') as f:
                    file_attachment = MIMEApplication(f.read(), Name=os.path.basename(file_path))
                    file_attachment['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                    msg.attach(file_attachment)

            '''

            email = EmailMessage(subject, html_content, from_email, [to_email])
            email.content_subtype = 'html'  # Set the primary content type to HTML
            email.send()
            print('Reminder successfully sent to IBIA Submitter!')

            #self.stdout.write(self.style.SUCCESS('Email sent successfully'))
       except Exception as e:
            logger.error(f'Error sending email: {e}', exc_info=True)
            print('Some problem has occured while sending a reminder email to the IBIA Submitter!')
            #self.stderr.write(self.style.ERROR(f'Error sending email: {e}'))
            raise e

'''
        ###InstrumentType.objects.create(Imaging_Type_ID=imaging_types.objects.get(Imaging_Type_ID=record[0]),Equipment_Name=record[1],Equipment_Type=record[2],Manufacturer=record[3],Model=record[4],status="Approved",user_id=1)## For instruments list update

'''
