from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('investor', 'Investor'),
        ('startup', 'Startup'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='investor')
    
    # Common profile fields
    phone = models.CharField(max_length=20, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)  # Whether profile is searchable
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"
    
    @property
    def full_name(self):
        if self.role == 'investor':
            return f"{self.first_name} {self.last_name}".strip()
        elif self.role == 'startup':
            return self.startup_name or self.username
        return self.username

class InvestorProfile(models.Model):
    INVESTMENT_STAGE_CHOICES = [
        ('seed', 'Seed'),
        ('series_a', 'Series A'),
        ('series_b', 'Series B'),
        ('series_c', 'Series C'),
        ('growth', 'Growth'),
        ('all', 'All Stages'),
    ]
    
    INVESTOR_TYPE_CHOICES = [
        ('angel', 'Angel Investor'),
        ('vc', 'Venture Capital'),
        ('pe', 'Private Equity'),
        ('corporate', 'Corporate VC'),
        ('family_office', 'Family Office'),
        ('accelerator', 'Accelerator'),
        ('incubator', 'Incubator'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='investor_profile')
    
    # Basic Information
    investment_firm = models.CharField(max_length=200, blank=True, null=True)
    position = models.CharField(max_length=100, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    # Investment Details
    investment_range_min = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    investment_range_max = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    preferred_investment_stages = models.JSONField(default=list, blank=True)
    investor_type = models.CharField(max_length=20, choices=INVESTOR_TYPE_CHOICES, blank=True, null=True)
    
    # Sector Preferences
    preferred_sectors = models.JSONField(default=list, blank=True)
    geographic_focus = models.JSONField(default=list, blank=True)
    
    # Portfolio Information
    portfolio_companies = models.IntegerField(default=0)
    total_investments = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Contact Information
    linkedin_url = models.URLField(blank=True, null=True)
    twitter_url = models.URLField(blank=True, null=True)
    website_url = models.URLField(blank=True, null=True)
    
    # Verification
    is_verified_investor = models.BooleanField(default=False)
    verification_documents = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.investment_firm or 'Individual Investor'}"
    
    @property
    def investment_range_display(self):
        if self.investment_range_min and self.investment_range_max:
            return f"${self.investment_range_min:,.0f} - ${self.investment_range_max:,.0f}"
        elif self.investment_range_min:
            return f"${self.investment_range_min:,.0f}+"
        return "Not specified"

class StartupProfile(models.Model):
    INDUSTRY_CHOICES = [
        ('software', 'Software/SaaS'),
        ('fintech', 'Fintech'),
        ('healthtech', 'Healthtech'),
        ('ecommerce', 'E-commerce'),
        ('ai_ml', 'AI/ML'),
        ('biotech', 'Biotech'),
        ('clean_tech', 'Clean Tech'),
        ('edtech', 'EdTech'),
        ('real_estate', 'Real Estate'),
        ('transportation', 'Transportation'),
        ('other', 'Other'),
    ]
    
    FUNDING_STAGE_CHOICES = [
        ('idea', 'Idea Stage'),
        ('pre_seed', 'Pre-Seed'),
        ('seed', 'Seed'),
        ('series_a', 'Series A'),
        ('series_b', 'Series B'),
        ('series_c', 'Series C'),
        ('growth', 'Growth'),
        ('ipo', 'IPO'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='startup_profile')
    
    # Basic Information
    startup_name = models.CharField(max_length=200)
    founder_name = models.CharField(max_length=100)
    co_founders = models.JSONField(default=list, blank=True)
    bio = models.TextField(blank=True, null=True)
    
    # Company Details
    industry_sector = models.CharField(max_length=20, choices=INDUSTRY_CHOICES)
    funding_stage = models.CharField(max_length=20, choices=FUNDING_STAGE_CHOICES)
    company_description = models.TextField()
    
    # Financial Information
    funding_raised = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    funding_goal = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    valuation = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    
    # Metrics
    team_size = models.IntegerField(default=1)
    customers_users = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Location
    headquarters = models.CharField(max_length=200, blank=True, null=True)
    founded_date = models.DateField(blank=True, null=True)
    
    # Contact Information
    website_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    twitter_url = models.URLField(blank=True, null=True)
    
    # Documents
    pitch_deck = models.FileField(upload_to='pitch_decks/', blank=True, null=True)
    financial_model = models.FileField(upload_to='financial_models/', blank=True, null=True)
    
    # Verification
    is_verified_startup = models.BooleanField(default=False)
    verification_documents = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.startup_name} - {self.founder_name}"
    
    @property
    def funding_progress(self):
        if self.funding_goal and self.funding_goal > 0:
            return min((self.funding_raised / self.funding_goal) * 100, 100)
        return 0

class Connection(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('blocked', 'Blocked'),
    ]
    
    investor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='investor_connections')
    startup = models.ForeignKey(User, on_delete=models.CASCADE, related_name='startup_connections')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['investor', 'startup']
    
    def __str__(self):
        return f"{self.investor.username} ↔ {self.startup.username} ({self.status})"

class Message(models.Model):
    connection = models.ForeignKey(Connection, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}..."
