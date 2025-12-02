from django import forms
from django.forms import ModelForm
from .models import Concept, Trio


class ConceptForm(forms.ModelForm):
    """Form to create/edit Concepts of any type: Integer, Currency, Fractional, Moment, Period.

    Fields are dynamically shown/hidden based on concept_type selection via JavaScript.
    """

    # Integer/Currency: single number field
    value = forms.DecimalField(required=False, label='Value', decimal_places=2)

    # Fractional: numerator, denominator, integer_part
    numerator = forms.IntegerField(required=False, label='Residual Numerator', widget=forms.NumberInput(attrs={'placeholder':'Residual numerator'}))
    denominator = forms.IntegerField(required=False, label='Denominator', min_value=1, widget=forms.NumberInput(attrs={'placeholder':'Denominator'}))
    integer_part = forms.IntegerField(required=False, label='Integer Part', widget=forms.NumberInput(attrs={'placeholder':'Integer'}))
    # Additional fractional fields: whole numerator and a copy of denominator
    whole_numerator = forms.IntegerField(required=False, label='Whole Numerator', widget=forms.NumberInput(attrs={'placeholder':'Whole numerator'}))
    denominator_copy = forms.IntegerField(required=False, label='Denominator (copy)', min_value=1, widget=forms.NumberInput(attrs={'placeholder':'Denominator (copy)'}))

    # Moment/Period: Year, Month, Day, Hour, Minute, Second (all optional)
    year = forms.IntegerField(required=False, min_value=0, label='Year')
    month = forms.IntegerField(required=False, min_value=1, max_value=12, label='Month')
    day = forms.IntegerField(required=False, min_value=1, max_value=31, label='Day')
    hour = forms.IntegerField(required=False, min_value=0, max_value=23, label='Hour')
    minute = forms.IntegerField(required=False, min_value=0, max_value=59, label='Minute')
    second = forms.IntegerField(required=False, min_value=0, max_value=59, label='Second')

    class Meta:
        model = Concept
        fields = ["title", "description", "concept_type"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Concept title"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Description (optional)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Default to MOMENT type
        self.fields['concept_type'].initial = Concept.TYPE_MOMENT
        
        # If editing an instance, populate fields from instance.data
        if self.instance and self.instance.pk and getattr(self.instance, 'data', None):
            d = self.instance.data or {}
            
            # Populate type-specific fields from data dict
            if self.instance.concept_type in [Concept.TYPE_INTEGER, Concept.TYPE_CURRENCY]:
                if d.get('value') is not None:
                    self.fields['value'].initial = d.get('value')
            
            elif self.instance.concept_type == Concept.TYPE_FRACTIONAL:
                if d.get('numerator') is not None:
                    self.fields['numerator'].initial = d.get('numerator')
                if d.get('denominator') is not None:
                    self.fields['denominator'].initial = d.get('denominator')
                if d.get('integer_part') is not None:
                    self.fields['integer_part'].initial = d.get('integer_part')
                if d.get('whole_numerator') is not None:
                    self.fields['whole_numerator'].initial = d.get('whole_numerator')
                if d.get('denominator_copy') is not None:
                    self.fields['denominator_copy'].initial = d.get('denominator_copy')
            
            elif self.instance.concept_type in [Concept.TYPE_MOMENT, Concept.TYPE_PERIOD]:
                for field in ('year', 'month', 'day', 'hour', 'minute', 'second'):
                    if d.get(field) is not None:
                        self.fields[field].initial = d.get(field)

    def clean(self):
        """Validate and assemble data based on concept_type."""
        cleaned_data = super().clean()
        concept_type = cleaned_data.get('concept_type')
        
        if not concept_type:
            raise forms.ValidationError("Concept type is required.")
        
        # For INTEGER/CURRENCY, require a value
        if concept_type in [Concept.TYPE_INTEGER, Concept.TYPE_CURRENCY]:
            value = cleaned_data.get('value')
            if value is None:
                raise forms.ValidationError(f"A value is required for {concept_type} concepts.")
        
        # For FRACTIONAL, require numerator and denominator
        elif concept_type == Concept.TYPE_FRACTIONAL:
            numerator = cleaned_data.get('numerator')
            denominator = cleaned_data.get('denominator')
            integer_part = cleaned_data.get('integer_part')
            whole_numerator = cleaned_data.get('whole_numerator')
            denom_copy = cleaned_data.get('denominator_copy')

            # Sync denominators if one provided
            if denominator is None and denom_copy is not None:
                denominator = denom_copy
                cleaned_data['denominator'] = denom_copy
            if denom_copy is None and denominator is not None:
                cleaned_data['denominator_copy'] = denominator

            if denominator in (None, 0):
                raise forms.ValidationError("Denominator is required and must be non-zero for fractional concepts.")

            # If whole_numerator supplied, derive integer and residual numerator from it
            if whole_numerator is not None:
                try:
                    integer_part = int(whole_numerator) // int(denominator)
                    numerator = int(whole_numerator) % int(denominator)
                    cleaned_data['integer_part'] = integer_part
                    cleaned_data['numerator'] = numerator
                except Exception:
                    pass

            # If integer present and numerator missing, default residual numerator to 0
            if integer_part is not None and numerator is None:
                cleaned_data['numerator'] = 0
                numerator = 0

            # At this point we need at least denominator and either numerator or whole_numerator or integer
            if numerator is None and whole_numerator is None and integer_part is None:
                raise forms.ValidationError("Provide at least an integer part, a residual numerator, or a whole numerator for fractional concepts.")

            # If whole_numerator not set, compute it from integer and numerator
            if whole_numerator is None:
                ip = int(cleaned_data.get('integer_part') or 0)
                num = int(cleaned_data.get('numerator') or 0)
                den = int(cleaned_data.get('denominator'))
                cleaned_data['whole_numerator'] = ip * den + num
        
        # For MOMENT/PERIOD, at least one date component should be provided
        elif concept_type in [Concept.TYPE_MOMENT, Concept.TYPE_PERIOD]:
            has_component = any(
                cleaned_data.get(f) is not None 
                for f in ('year', 'month', 'day', 'hour', 'minute', 'second')
            )
            if not has_component:
                raise forms.ValidationError(f"At least one date/time component is required for {concept_type} concepts.")
        
        return cleaned_data

    def save(self, commit=True):
        """Assemble the data dict from form fields based on concept_type before saving."""
        instance = super().save(commit=False)
        concept_type = self.cleaned_data.get('concept_type')
        
        # Assemble data dict based on type
        if concept_type in [Concept.TYPE_INTEGER, Concept.TYPE_CURRENCY]:
            instance.data = {'value': self.cleaned_data.get('value')}
        
        elif concept_type == Concept.TYPE_FRACTIONAL:
            instance.data = {
                'numerator': self.cleaned_data.get('numerator'),
                'denominator': self.cleaned_data.get('denominator'),
                'integer_part': self.cleaned_data.get('integer_part'),
                'whole_numerator': self.cleaned_data.get('whole_numerator'),
                'denominator_copy': self.cleaned_data.get('denominator_copy'),
            }
        
        elif concept_type in [Concept.TYPE_MOMENT, Concept.TYPE_PERIOD]:
            # Store only non-null date components
            instance.data = {
                k: self.cleaned_data.get(k)
                for k in ('year', 'month', 'day', 'hour', 'minute', 'second')
                if self.cleaned_data.get(k) is not None
            }
        
        if commit:
            instance.save()
        return instance


class TrioForm(forms.ModelForm):
    """Form to create/edit Trios linking three Concepts (Since - Period - Until)."""

    since_concept = forms.ModelChoiceField(
        queryset=Concept.objects.filter(concept_type=Concept.TYPE_MOMENT),
        label='Since (Date)'
    )
    period_concept = forms.ModelChoiceField(
        queryset=Concept.objects.filter(concept_type=Concept.TYPE_PERIOD),
        label='Period (Duration)'
    )
    until_concept = forms.ModelChoiceField(
        queryset=Concept.objects.filter(concept_type=Concept.TYPE_MOMENT),
        required=False,
        label='Until (Date, optional — defaults to Now)'
    )

    class Meta:
        model = Trio
        fields = ['since_concept', 'period_concept', 'until_concept']

    def clean(self):
        """Validate that the Trio links the correct Concept types."""
        cleaned_data = super().clean()
        since = cleaned_data.get('since_concept')
        period = cleaned_data.get('period_concept')
        until = cleaned_data.get('until_concept')
        
        if since and since.concept_type != Concept.TYPE_MOMENT:
            raise forms.ValidationError("Since concept must be of type Moment.")
        if period and period.concept_type != Concept.TYPE_PERIOD:
            raise forms.ValidationError("Period concept must be of type Period.")
        if until and until.concept_type != Concept.TYPE_MOMENT:
            raise forms.ValidationError("Until concept must be of type Moment (or left blank).")
        
        return cleaned_data

