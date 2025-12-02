from django.db import models


class Supplier(models.Model):
	name = models.CharField(max_length=255, unique=True)
	contact = models.CharField(max_length=255, blank=True, default='')
	# optional contact person and address fields added
	contact_person = models.CharField(max_length=255, blank=True, default='')
	address = models.TextField(blank=True, default='')

	def __str__(self):
		return self.name


class SupplierEvaluation(models.Model):
	supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='evaluations')
	rating = models.DecimalField(max_digits=3, decimal_places=1)  # e.g. 4.5
	# notification read/unread flag for supplier evaluations
	read = models.BooleanField(default=False)
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"{self.supplier.name} — {self.rating}/5.0"


class Product(models.Model):
	name = models.CharField(max_length=255, unique=True)
	current_stock = models.PositiveIntegerField(default=0)
	reorder_level = models.PositiveIntegerField(default=0)

	def is_low_stock(self, threshold_fraction=0.2):
		"""Return True if current_stock is less than or equal to threshold_fraction of reorder_level."""
		try:
			if self.reorder_level <= 0:
				return False
			return self.current_stock <= (self.reorder_level * threshold_fraction)
		except Exception:
			return False

	def percent_of_reorder(self):
		if self.reorder_level == 0:
			return 0
		return round((self.current_stock / self.reorder_level) * 100, 1)

	def __str__(self):
		return f"{self.name} ({self.current_stock}/{self.reorder_level})"

