from celery import shared_task
import subprocess

@shared_task
def run_shell_script():
    subprocess.run(['/home/ibdc/ibia/dir_size_cp.sh'], check=True)

'''
#from django.core.mail import send_mail

#def send_daily_email():
#    send_mail(
 #       'Daily Update',
  #      'This is your daily update email.',
#        'bioinfo.arun@gmail.com',
 #       ['bioinfo.arun@gmail.com'],
  #      fail_silently=False,
   # )
'''
