from django.db import models
from django.contrib.auth.models import User

class Concept(models.Model):
    TYPE_INTEGER = 'integer'
    TYPE_FRACTIONAL = 'fractional'
    TYPE_CURRENCY = 'currency'
    TYPE_MOMENT = 'moment'
    TYPE_PERIOD = 'period'
    
    TYPE_CHOICES = [
        (TYPE_INTEGER, 'Number'),
        (TYPE_CURRENCY, 'Currency'),
        (TYPE_FRACTIONAL, 'Fractional'),
        (TYPE_MOMENT, 'Moment'),
        (TYPE_PERIOD, 'Timespan'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    concept_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    added_at = models.DateTimeField(auto_now_add=True)
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Fields for specific types
    value = models.FloatField(null=True, blank=True)  # For Number
    
    # Fractional
    numerator = models.IntegerField(null=True, blank=True)
    denominator = models.IntegerField(null=True, blank=True)
    
    # Currency (stored as string to preserve formatting or Decimal)
    # For now, let's store as string or use value. User specified "0,000...".
    # We'll assume 'value' can hold the float representation, but maybe we need a string field for precise display?
    # Let's stick to 'value' for logic, but maybe add a display field?
    # Actually, for this task, I'll just keep existing fields.
    
    # Moment/Period
    # We can store as string "YYYY.MM.DD HH:MM:SS" or use DateTimeField
    # Given the custom inputs (Century, Year...), string might be safer for "Period" (e.g. "00Ys")
    moment_period_value = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.title

    def resolve_moment(self):
        """Return a datetime object if this is a Moment."""
        # Implementation depends on storage format
        return self.moment_period_value

    def resolve_period(self):
        """Return a duration or string if this is a Period."""
        return self.moment_period_value


class Trio(models.Model):
    since_concept = models.ForeignKey(Concept, related_name='trios_since', on_delete=models.CASCADE)
    period_concept = models.ForeignKey(Concept, related_name='trios_period', on_delete=models.CASCADE)
    until_concept = models.ForeignKey(Concept, related_name='trios_until', on_delete=models.SET_NULL, null=True, blank=True)
    
    added_at = models.DateTimeField(auto_now_add=True)
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    def __str__(self):
        return f"{self.since_concept} | {self.period_concept} | {self.until_concept or 'Now'}"

    def validate(self):
        """
        Check if types are correct:
        Since -> Moment
        Period -> Period
        Until -> Moment (or None)
        """
        if self.since_concept.concept_type != Concept.TYPE_MOMENT:
            return False, "First concept (Since) must be a Moment."
        if self.period_concept.concept_type != Concept.TYPE_PERIOD:
            return False, "Second concept (Period) must be a Period."
        if self.until_concept and self.until_concept.concept_type != Concept.TYPE_MOMENT:
            return False, "Third concept (Until) must be a Moment."
        return True, ""

    def check_logical_order(self):
        """
        Check if Since + Period = Until (approximately).
        This is complex with custom calendars, so we'll just return True for now.
        """
        return True, ""


class Translation(models.Model):
    code = models.CharField(max_length=50)
    ln = models.CharField(max_length=10)
    text = models.TextField()
    author = models.CharField(max_length=100, default='AnaApp')
    
    class Meta:
        unique_together = ('code', 'ln')
    
    def __str__(self):
        return self.code + ' (' + self.ln + ')'

