from django import template
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.core import signing # For visualizer URL safety
import re
register = template.Library()

@register.filter(name='access')
def access(value, arg):
    if arg in value:
        return value[arg]
    else:
        return 'N/A'

@register.filter(name='access_numeric')
def access(value, arg):
    if arg in value:
        return value[arg]
    else:
        return '0'

@register.filter
def endswith(value, arg):
    return value.endswith(arg)

@register.filter
def split(value, key):
    value.split("key")
    return value.split(key)

@register.filter
def base64_encode(value):
    value_bytes = force_bytes(value)
    encoded_value = urlsafe_base64_encode(value_bytes)
    return encoded_value

@register.filter
def replace_units(value):
    if not isinstance(value, str):
        return value

    # Replace only unit suffixes (not parts of longer strings)
    value = re.sub(r'(?<=\d)K\b', 'KB', value)
    value = re.sub(r'(?<=\d)M\b', 'MB', value)
    value = re.sub(r'(?<=\d)G\b', 'GB', value)
    value = re.sub(r'(?<=\d)T\b', 'TB', value)
    value = re.sub(r'(?<=\d)P\b', 'PB', value)
    return value

@register.filter(name='get_item')
def get_item(dictionary, key):
    """Access dictionary key in template dynamically."""
    return dictionary.get(key, '')

@register.filter
def last_two_dirs(value):# For DICOM viewer (pick last two dir names)
    if not value:
        return ""
    parts = value.strip("/").split("/")
    return "/".join(parts[-2:])

@register.filter# For visualizer URL safety
def sign_path(value):
    return signing.dumps(value)

