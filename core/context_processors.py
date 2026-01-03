def hospital_info(request):
    """Context processor to add hospital information to all templates"""
    return {
        'hospital_name': 'Sehat Clinic',
        'hospital_address': 'Karachi, Pakistan',
        'hospital_phone': '(021) 3456-7890',
        'hospital_email': 'info@sehatclinic.com',
    }