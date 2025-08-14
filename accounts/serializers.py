from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, InvestorProfile, StartupProfile, Connection, Message

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_verified', 'is_public', 'created_at']
        read_only_fields = ['id', 'created_at']

class InvestorProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    investment_range_display = serializers.ReadOnlyField()
    
    class Meta:
        model = InvestorProfile
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class StartupProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    funding_progress = serializers.ReadOnlyField()
    
    class Meta:
        model = StartupProfile
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class InvestorRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    
    # Investor-specific fields
    investment_firm = serializers.CharField(max_length=200, required=False, allow_blank=True)
    position = serializers.CharField(max_length=100, required=False, allow_blank=True)
    investment_range_min = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    investment_range_max = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    preferred_sectors = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    investor_type = serializers.ChoiceField(choices=InvestorProfile.INVESTOR_TYPE_CHOICES, required=False, allow_blank=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'confirm_password', 'first_name', 'last_name', 'phone',
            'investment_firm', 'position', 'investment_range_min', 'investment_range_max',
            'preferred_sectors', 'investor_type'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        # Remove confirm_password from validated_data
        validated_data.pop('confirm_password')
        
        # Extract investor-specific data
        investor_data = {
            'investment_firm': validated_data.pop('investment_firm', ''),
            'position': validated_data.pop('position', ''),
            'investment_range_min': validated_data.pop('investment_range_min', None),
            'investment_range_max': validated_data.pop('investment_range_max', None),
            'preferred_sectors': validated_data.pop('preferred_sectors', []),
            'investor_type': validated_data.pop('investor_type', ''),
        }
        
        # Create user
        validated_data['role'] = 'investor'
        user = User.objects.create_user(**validated_data)
        
        # Create investor profile
        InvestorProfile.objects.create(user=user, **investor_data)
        
        return user

class StartupRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    
    # Startup-specific fields
    startup_name = serializers.CharField(max_length=200)
    founder_name = serializers.CharField(max_length=100)
    industry_sector = serializers.ChoiceField(choices=StartupProfile.INDUSTRY_CHOICES)
    funding_stage = serializers.ChoiceField(choices=StartupProfile.FUNDING_STAGE_CHOICES)
    company_description = serializers.CharField()
    funding_goal = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    team_size = serializers.IntegerField(default=1, min_value=1)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'confirm_password', 'phone',
            'startup_name', 'founder_name', 'industry_sector', 'funding_stage',
            'company_description', 'funding_goal', 'team_size'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        # Remove confirm_password from validated_data
        validated_data.pop('confirm_password')
        
        # Extract startup-specific data
        startup_data = {
            'startup_name': validated_data.pop('startup_name'),
            'founder_name': validated_data.pop('founder_name'),
            'industry_sector': validated_data.pop('industry_sector'),
            'funding_stage': validated_data.pop('funding_stage'),
            'company_description': validated_data.pop('company_description'),
            'funding_goal': validated_data.pop('funding_goal', None),
            'team_size': validated_data.pop('team_size', 1),
        }
        
        # Create user
        validated_data['role'] = 'startup'
        user = User.objects.create_user(**validated_data)
        
        # Create startup profile
        StartupProfile.objects.create(user=user, **startup_data)
        
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include username and password')
        
        return attrs

class ConnectionSerializer(serializers.ModelSerializer):
    investor = UserSerializer(read_only=True)
    startup = UserSerializer(read_only=True)
    
    class Meta:
        model = Connection
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

class InvestorSearchSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    investment_range_display = serializers.ReadOnlyField()
    
    class Meta:
        model = InvestorProfile
        fields = [
            'id', 'user', 'investment_firm', 'position', 'bio', 'investment_range_display',
            'preferred_investment_stages', 'investor_type', 'preferred_sectors',
            'portfolio_companies', 'total_investments', 'is_verified_investor',
            'linkedin_url', 'website_url', 'created_at'
        ]

class StartupSearchSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    funding_progress = serializers.ReadOnlyField()
    
    class Meta:
        model = StartupProfile
        fields = [
            'id', 'user', 'startup_name', 'founder_name', 'bio', 'industry_sector',
            'funding_stage', 'company_description', 'funding_raised', 'funding_goal',
            'funding_progress', 'team_size', 'customers_users', 'revenue',
            'headquarters', 'founded_date', 'is_verified_startup',
            'website_url', 'linkedin_url', 'created_at'
        ]
