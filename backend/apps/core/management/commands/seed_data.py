"""
Django management command: seed_data
Usage:  python manage.py seed_data
        python manage.py seed_data --clear    ← wipe first, then seed

Populates the database with realistic demo data so anyone who clones
the project from GitHub can immediately see a working system.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Seed the database with demo inventory data for development/showcase'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self._clear_data()

        self.stdout.write(self.style.MIGRATE_HEADING('\n  Seeding demo data...\n'))
        self._seed_suppliers()
        self._seed_departments()
        self._seed_inventory()
        self._seed_transactions()
        self._seed_compliance()
        self._print_summary()

    # ──────────────────────────────────────────────────────────────────────
    def _clear_data(self):
        from apps.inventory.models import InventoryItem
        from apps.transactions.models import Transaction
        from apps.suppliers.models import Supplier
        from apps.departments.models import Department, DepartmentAllocation
        from apps.compliance.models import ComplianceRecord
        from apps.notifications.models import Notification
        from apps.audit.models import AuditLog

        self.stdout.write('  Clearing existing data...')
        AuditLog.objects.all().delete()
        ComplianceRecord.objects.all().delete()
        DepartmentAllocation.objects.all().delete()
        Transaction.objects.all().delete()
        Notification.objects.all().delete()
        InventoryItem.objects.all().delete()
        Department.objects.all().delete()
        Supplier.objects.all().delete()
        self.stdout.write(self.style.WARNING('  [OK] Existing data cleared\n'))

    # ----------------------------------------------------------------------
    def _seed_suppliers(self):
        from apps.suppliers.models import Supplier

        suppliers = [
            {'name': 'MedSupply Inc.',          'contact_person': 'John Anderson',   'email': 'john@medsupply.com',       'phone': '+1-800-555-0101', 'address': '123 Medical Ave, New York, NY 10001'},
            {'name': 'Pharma Solutions',         'contact_person': 'Sarah Johnson',   'email': 'sarah@pharma.com',         'phone': '+1-800-555-0102', 'address': '456 Pharma Blvd, Chicago, IL 60601'},
            {'name': 'Hospital Equipment Co.',   'contact_person': 'Mike Williams',   'email': 'mike@hospequip.com',       'phone': '+1-800-555-0103', 'address': '789 Equipment Dr, Houston, TX 77001'},
            {'name': 'Global Medical Supplies',  'contact_person': 'Priya Sharma',    'email': 'priya@globalmed.com',      'phone': '+91-98765-43210', 'address': 'Plot 12, MIDC, Pune 411019'},
            {'name': 'BioTech Reagents Ltd.',    'contact_person': 'David Chen',      'email': 'david@biotechreagents.com','phone': '+1-800-555-0105', 'address': '321 Lab Way, San Diego, CA 92101'},
        ]
        count = 0
        for data in suppliers:
            _, created = Supplier.objects.get_or_create(email=data['email'], defaults=data)
            if created:
                count += 1
        self.stdout.write(f'  [OK] Suppliers          : {count} created')

    # ----------------------------------------------------------------------
    def _seed_departments(self):
        from apps.departments.models import Department

        departments = [
            {'name': 'Cardiology',       'description': 'Heart and cardiovascular care unit',       'contact_info': 'cardio@medcollege.edu'},
            {'name': 'Emergency',        'description': 'Emergency and trauma care department',      'contact_info': 'emergency@medcollege.edu'},
            {'name': 'Laboratory',       'description': 'Pathology and diagnostic laboratory',       'contact_info': 'lab@medcollege.edu'},
            {'name': 'Surgery',          'description': 'General and specialized surgical unit',     'contact_info': 'surgery@medcollege.edu'},
            {'name': 'Pediatrics',       'description': 'Children health and care department',       'contact_info': 'pediatrics@medcollege.edu'},
            {'name': 'ICU',              'description': 'Intensive Care Unit',                       'contact_info': 'icu@medcollege.edu'},
            {'name': 'Pharmacy',         'description': 'In-house pharmacy and drug dispensary',     'contact_info': 'pharmacy@medcollege.edu'},
            {'name': 'Endocrinology',    'description': 'Hormonal and metabolic disorders unit',     'contact_info': 'endo@medcollege.edu'},
        ]
        count = 0
        for data in departments:
            _, created = Department.objects.get_or_create(name=data['name'], defaults=data)
            if created:
                count += 1
        self.stdout.write(f'  [OK] Departments        : {count} created')

    # ----------------------------------------------------------------------
    def _seed_inventory(self):
        from apps.inventory.models import InventoryItem

        today = date.today()

        items = [
            # -- Healthy stock -------------------------------------------
            {
                'item_code': 'SG-001', 'name': 'Surgical Gloves - Latex',
                'category': 'PPE', 'unit': 'boxes',
                'total_quantity': 1000, 'available_quantity': 1000, 'issued_quantity': 0,
                'minimum_threshold': 100, 'location': 'Store Room 1',
                'manufacturer': '3M Healthcare', 'department': 'Surgery',
                'description': 'Sterile latex surgical gloves, size M/L',
                'expiry_date': today + timedelta(days=730),
                'compliance_standards': ['ISO 9001', 'CE Marking'],
            },
            {
                'item_code': 'SY-005', 'name': 'Syringes - 5ml',
                'category': 'Consumables', 'unit': 'pcs',
                'total_quantity': 500, 'available_quantity': 500, 'issued_quantity': 0,
                'minimum_threshold': 50, 'location': 'Pharmacy Store A',
                'manufacturer': 'BD Medical', 'department': 'General',
                'description': '5ml disposable syringes with 21G needle',
                'expiry_date': today + timedelta(days=545),
                'compliance_standards': ['ISO 13485', 'CE Marking'],
            },
            {
                'item_code': 'SM-N95', 'name': 'Surgical Masks - N95',
                'category': 'PPE', 'unit': 'boxes',
                'total_quantity': 2000, 'available_quantity': 1919, 'issued_quantity': 81,
                'minimum_threshold': 200, 'location': 'Room PP-001',
                'manufacturer': 'Honeywell', 'department': 'General',
                'description': 'N95 respirator masks, NIOSH approved',
                'expiry_date': today + timedelta(days=365),
                'compliance_standards': ['FDA 21 CFR', 'CE Marking', 'CDSCO'],
            },
            {
                'item_code': 'OX-001', 'name': 'Oxygen Cylinders',
                'category': 'Equipment', 'unit': 'cylinders',
                'total_quantity': 20, 'available_quantity': 20, 'issued_quantity': 0,
                'minimum_threshold': 5, 'location': 'ICU Store',
                'manufacturer': 'Linde Medical', 'department': 'ICU',
                'description': 'Medical grade oxygen cylinders, 10L',
                'expiry_date': today + timedelta(days=1095),
                'compliance_standards': ['ISO 9001', 'WHO GMP'],
            },
            {
                'item_code': 'ECG-001', 'name': 'Electrocardiograph Machine',
                'category': 'Equipment', 'unit': 'pcs',
                'total_quantity': 3, 'available_quantity': 3, 'issued_quantity': 0,
                'minimum_threshold': 1, 'location': 'Cardiology Lab',
                'manufacturer': 'GE Healthcare', 'department': 'Cardiology',
                'description': '12-lead ECG machine with touchscreen',
                'expiry_date': today + timedelta(days=1095),
                'compliance_standards': ['ISO 13485', 'FDA 21 CFR'],
            },

            # -- Low stock -----------------------------------------------
            {
                'item_code': 'BP-001', 'name': 'Blood Pressure Cuffs',
                'category': 'Equipment', 'unit': 'pcs',
                'total_quantity': 8, 'available_quantity': 3, 'issued_quantity': 5,
                'minimum_threshold': 10, 'location': 'Room C-101',
                'manufacturer': 'Omron Medical', 'department': 'Cardiology',
                'description': 'Adult BP cuffs for manual sphygmomanometers',
                'expiry_date': None,
                'compliance_standards': ['CE Marking'],
            },
            {
                'item_code': 'IV-500', 'name': 'IV Saline Bags 500ml',
                'category': 'Consumables', 'unit': 'bags',
                'total_quantity': 25, 'available_quantity': 4, 'issued_quantity': 21,
                'minimum_threshold': 20, 'location': 'Pharmacy Store A',
                'manufacturer': 'Baxter', 'department': 'ICU',
                'description': 'Normal saline 0.9% IV infusion bags',
                'expiry_date': today + timedelta(days=90),
                'compliance_standards': ['WHO GMP', 'FDA 21 CFR'],
            },
            {
                'item_code': 'NT-002', 'name': 'Nitrile Gloves (M)',
                'category': 'PPE', 'unit': 'boxes',
                'total_quantity': 10, 'available_quantity': 2, 'issued_quantity': 8,
                'minimum_threshold': 15, 'location': 'Store Room 2',
                'manufacturer': 'Kimberly-Clark', 'department': 'Surgery',
                'description': 'Medium nitrile examination gloves, powder-free',
                'expiry_date': today + timedelta(days=180),
                'compliance_standards': ['CE Marking'],
            },
            {
                'item_code': 'IN-INS', 'name': 'Insulin Syringes 1ml',
                'category': 'Consumables', 'unit': 'boxes',
                'total_quantity': 12, 'available_quantity': 3, 'issued_quantity': 9,
                'minimum_threshold': 10, 'location': 'Endocrinology Store',
                'manufacturer': 'BD Medical', 'department': 'Endocrinology',
                'description': '1ml insulin syringes with 28G needle',
                'expiry_date': today + timedelta(days=18),   # near expiry + low stock
                'compliance_standards': ['ISO 13485'],
            },

            # -- Near expiry (within 30 days) ----------------------------
            {
                'item_code': 'RG-TEST', 'name': 'Rapid Test Reagent Kit',
                'category': 'Diagnostics', 'unit': 'kits',
                'total_quantity': 30, 'available_quantity': 18, 'issued_quantity': 12,
                'minimum_threshold': 5, 'location': 'Lab Refrigerator 1',
                'manufacturer': 'Abbott Diagnostics', 'department': 'Laboratory',
                'description': 'Rapid diagnostic reagents for blood panel tests',
                'expiry_date': today + timedelta(days=7),
                'compliance_standards': ['ISO 13485', 'FDA 21 CFR'],
            },
            {
                'item_code': 'AM-250', 'name': 'Amoxicillin 250mg Capsules',
                'category': 'Pharmaceuticals', 'unit': 'strips',
                'total_quantity': 120, 'available_quantity': 100, 'issued_quantity': 20,
                'minimum_threshold': 30, 'location': 'Pharmacy Cabinet B',
                'manufacturer': 'Cipla', 'department': 'Pharmacy',
                'description': 'Antibiotic capsules for bacterial infections',
                'expiry_date': today + timedelta(days=12),
                'compliance_standards': ['WHO GMP', 'CDSCO'],
            },
            {
                'item_code': 'DX-5ML', 'name': 'Dextrose 5% Injection',
                'category': 'Consumables', 'unit': 'vials',
                'total_quantity': 60, 'available_quantity': 55, 'issued_quantity': 5,
                'minimum_threshold': 10, 'location': 'ICU Store',
                'manufacturer': 'Pfizer', 'department': 'ICU',
                'description': 'Dextrose 5% in water for IV administration',
                'expiry_date': today + timedelta(days=22),
                'compliance_standards': ['WHO GMP', 'FDA 21 CFR'],
            },

            # -- Expired -------------------------------------------------
            {
                'item_code': 'EP-KIT1', 'name': 'Epinephrine Auto-injector',
                'category': 'Emergency', 'unit': 'pcs',
                'total_quantity': 15, 'available_quantity': 15, 'issued_quantity': 0,
                'minimum_threshold': 5, 'location': 'Emergency Cabinet',
                'manufacturer': 'Mylan', 'department': 'Emergency',
                'description': 'Epinephrine 0.3mg auto-injectors for anaphylaxis',
                'expiry_date': today - timedelta(days=30),
                'compliance_standards': ['FDA 21 CFR'],
            },
            {
                'item_code': 'HG-TEST', 'name': 'Hemoglobin Test Strips',
                'category': 'Diagnostics', 'unit': 'packs',
                'total_quantity': 40, 'available_quantity': 35, 'issued_quantity': 5,
                'minimum_threshold': 10, 'location': 'Lab Cabinet C',
                'manufacturer': 'Roche Diagnostics', 'department': 'Laboratory',
                'description': 'Test strips for point-of-care hemoglobin testing',
                'expiry_date': today - timedelta(days=15),
                'compliance_standards': ['ISO 13485', 'CE Marking'],
            },
        ]

        count = 0
        for data in items:
            standards = data.pop('compliance_standards', [])
            item, created = InventoryItem.objects.get_or_create(
                item_code=data['item_code'], defaults=data
            )
            if created:
                item.is_low_stock = item.available_quantity <= item.minimum_threshold
                item.compliance_standards = standards
                item.save()
                count += 1
        self.stdout.write(f'  [OK] Inventory items    : {count} created')

    # ----------------------------------------------------------------------
    def _seed_transactions(self):
        from apps.transactions.models import Transaction
        from apps.inventory.models import InventoryItem

        demo_user_uid = 'demo-admin-user'

        tx_data = [
            {'item_code': 'SG-001', 'type': 'ISSUE',   'quantity': 50,  'department': 'Surgery',      'notes': 'Weekly surgical supply'},
            {'item_code': 'SY-005', 'type': 'RESTOCK', 'quantity': 200, 'department': 'General',      'notes': 'Monthly restock from MedSupply Inc.'},
            {'item_code': 'SM-N95', 'type': 'ISSUE',   'quantity': 81,  'department': 'Emergency',    'notes': 'Emergency department monthly allocation'},
            {'item_code': 'IV-500', 'type': 'ISSUE',   'quantity': 21,  'department': 'ICU',          'notes': 'ICU weekly saline allocation'},
            {'item_code': 'AM-250', 'type': 'ISSUE',   'quantity': 20,  'department': 'Pharmacy',     'notes': 'Dispensed to outpatient pharmacy'},
            {'item_code': 'SG-001', 'type': 'RETURN',  'quantity': 10,  'department': 'Surgery',      'notes': 'Unused stock returned from OR'},
            {'item_code': 'RG-TEST','type': 'ISSUE',   'quantity': 12,  'department': 'Laboratory',   'notes': 'Lab panel tests batch'},
        ]

        count = 0
        for data in tx_data:
            try:
                item = InventoryItem.objects.get(item_code=data['item_code'])
                _, created = Transaction.objects.get_or_create(
                    type=data['type'],
                    item_id=str(item.id),
                    quantity=data['quantity'],
                    department=data.get('department', ''),
                    defaults={
                        'requester_uid': demo_user_uid,
                        'requester_name': 'Demo Admin',
                        'notes': data.get('notes', ''),
                        'status': 'APPROVED' if data['type'] != 'REQUEST' else 'PENDING',
                    }
                )
                if created:
                    count += 1
            except InventoryItem.DoesNotExist:
                pass
        self.stdout.write(f'  [OK] Transactions       : {count} created')

    # ----------------------------------------------------------------------
    def _seed_compliance(self):
        from apps.compliance.models import ComplianceRecord
        from apps.inventory.models import InventoryItem

        records = [
            {'item_code': 'SM-N95',  'standards': ['FDA 21 CFR', 'CE Marking'], 'details': 'Annual FDA audit passed. CE mark renewed.'},
            {'item_code': 'ECG-001', 'standards': ['ISO 13485', 'FDA 21 CFR'],  'details': 'Medical device certification verified.'},
            {'item_code': 'AM-250',  'standards': ['WHO GMP', 'CDSCO'],         'details': 'Batch QC report approved by pharmacy.'},
        ]

        count = 0
        for data in records:
            try:
                item = InventoryItem.objects.get(item_code=data['item_code'])
                _, created = ComplianceRecord.objects.get_or_create(
                    item_id=str(item.id),
                    defaults={
                        'standards': data['standards'],
                        'details': data['details'],
                        'recorded_by': 'seed_data',
                    }
                )
                if created:
                    count += 1
            except InventoryItem.DoesNotExist:
                pass
        self.stdout.write(f'  [OK] Compliance records : {count} created')

    # ----------------------------------------------------------------------
    def _print_summary(self):
        from apps.inventory.models import InventoryItem
        from apps.transactions.models import Transaction
        from apps.suppliers.models import Supplier
        from apps.departments.models import Department
        from datetime import date, timedelta

        today = date.today()
        total   = InventoryItem.objects.count()
        low     = InventoryItem.objects.filter(is_low_stock=True).count()
        expiring= InventoryItem.objects.filter(
                      expiry_date__gte=today,
                      expiry_date__lte=today + timedelta(days=30)
                  ).count()
        expired = InventoryItem.objects.filter(expiry_date__lt=today).count()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('[DONE] Seeding complete!\n'))
        self.stdout.write(f'   Inventory items : {total}  ({low} low stock, {expiring} expiring, {expired} expired)')
        self.stdout.write(f'   Transactions    : {Transaction.objects.count()}')
        self.stdout.write(f'   Suppliers       : {Supplier.objects.count()}')
        self.stdout.write(f'   Departments     : {Department.objects.count()}')
        self.stdout.write('')
        self.stdout.write('   Run the app and log in to see the demo data.')
        self.stdout.write('')
