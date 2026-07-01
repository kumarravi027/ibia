from file_upload1.models import ActiveURl_IP_Perday, Backup_ActiveURl_IP_Perday

# Fetch all the rows from ActiveURl_IP_Perday
active_urls = ActiveURl_IP_Perday.objects.all()

#print(str(active_urls.query))

if not active_urls.exists():
    # If no active URLs are found, provide a user-friendly message
    messages.error(request, "No active URLs to backup.")
    print("No active URLs to backup.")    

else:
    # Log the number of rows before backup
    print(f"Number of rows in ActiveURl_IP_Perday before backup: {active_urls.count()}")

    # Copy all rows into Backup_ActiveURl_IP_Perday
    for active_url in active_urls:
        Backup_ActiveURl_IP_Perday.objects.create(
            ActiveURl_IP_Perday_id=active_url.pk,  # Linking the original ActiveURl_IP_Perday record
            share_data_id=active_url.share_data_id,
            ip_address=active_url.ip_address,
            study=active_url.study,
            download_count=active_url.download_count,
            created=active_url.created,
            modified=active_url.modified,
            db_status=active_url.db_status,
            action_call=active_url.action_call
        )

    # Log the number of rows in the backup table
    print(f"Number of rows backed up to Backup_ActiveURl_IP_Perday: {Backup_ActiveURl_IP_Perday.objects.count()}")

    # Now try to delete all rows from ActiveURl_IP_Perday
    delete_count, _ = active_urls.delete()

    if delete_count == 0:
        print("No rows deleted from ActiveURl_IP_Perday.")
        messages.warning(request, "No rows deleted from ActiveURl_IP_Perday.")
    else:
        print(f"Successfully deleted {delete_count} rows from ActiveURl_IP_Perday.")
        messages.success(request, f"Successfully deleted {delete_count} rows from ActiveURl_IP_Perday.")
