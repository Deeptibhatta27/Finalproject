from rest_framework.views import APIView 
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.http import HttpResponse
from django.contrib.auth.hashers import make_password
from django.db.models import Q
from django.core.paginator import Paginator

from .models import User, InvestorProfile, StartupProfile, Connection, Message
from .permissions import IsAdmin, IsInvestor, IsStartup
from .serializers import (
    UserSerializer, InvestorProfileSerializer, StartupProfileSerializer,
    InvestorRegistrationSerializer, StartupRegistrationSerializer,
    LoginSerializer, ConnectionSerializer, MessageSerializer,
    InvestorSearchSerializer, StartupSearchSerializer
)

# ========== Authentication Views ==========

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token['role'] = user.role
        token['username'] = user.username
        token['user_id'] = user.id
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['role'] = self.user.role
        data['username'] = self.user.username
        data['user_id'] = self.user.id
        
        # Add role-specific redirect information
        if self.user.role == 'investor':
            data['redirect_url'] = '/investor/dashboard'
        elif self.user.role == 'startup':
            data['redirect_url'] = '/startup/dashboard'
        else:
            data['redirect_url'] = '/'
            
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

# ========== Registration Views ==========

class InvestorRegisterView(APIView):
    def post(self, request):
        serializer = InvestorRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'Investor registered successfully',
                'user_id': user.id,
                'role': user.role
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class StartupRegisterView(APIView):
    def post(self, request):
        serializer = StartupRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'Startup registered successfully',
                'user_id': user.id,
                'role': user.role
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ========== Profile Views ==========

class InvestorProfileView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]
    
    def get(self, request):
        try:
            profile = request.user.investor_profile
            serializer = InvestorProfileSerializer(profile)
            return Response(serializer.data)
        except InvestorProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request):
        try:
            profile = request.user.investor_profile
            serializer = InvestorProfileSerializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except InvestorProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

class StartupProfileView(APIView):
    permission_classes = [IsAuthenticated, IsStartup]
    
    def get(self, request):
        try:
            profile = request.user.startup_profile
            serializer = StartupProfileSerializer(profile)
            return Response(serializer.data)
        except StartupProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request):
        try:
            profile = request.user.startup_profile
            serializer = StartupProfileSerializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except StartupProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

# ========== Search Views ==========

class InvestorSearchView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Only startups can search for investors
        if request.user.role != 'startup':
            return Response({'error': 'Only startups can search for investors'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get search parameters
        query = request.GET.get('q', '')
        sector = request.GET.get('sector', '')
        investment_stage = request.GET.get('stage', '')
        investor_type = request.GET.get('type', '')
        min_investment = request.GET.get('min_investment', '')
        max_investment = request.GET.get('max_investment', '')
        
        # Build query
        queryset = InvestorProfile.objects.filter(user__is_public=True, user__is_active=True)
        
        if query:
            queryset = queryset.filter(
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query) |
                Q(investment_firm__icontains=query) |
                Q(bio__icontains=query)
            )
        
        if sector:
            queryset = queryset.filter(preferred_sectors__contains=[sector])
        
        if investment_stage:
            queryset = queryset.filter(preferred_investment_stages__contains=[investment_stage])
        
        if investor_type:
            queryset = queryset.filter(investor_type=investor_type)
        
        if min_investment:
            queryset = queryset.filter(investment_range_min__gte=min_investment)
        
        if max_investment:
            queryset = queryset.filter(investment_range_max__lte=max_investment)
        
        # Pagination
        page = request.GET.get('page', 1)
        paginator = Paginator(queryset, 20)
        investors = paginator.get_page(page)
        
        serializer = InvestorSearchSerializer(investors, many=True)
        return Response({
            'results': serializer.data,
            'count': paginator.count,
            'pages': paginator.num_pages,
            'current_page': page
        })

class StartupSearchView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Only investors can search for startups
        if request.user.role != 'investor':
            return Response({'error': 'Only investors can search for startups'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get search parameters
        query = request.GET.get('q', '')
        sector = request.GET.get('sector', '')
        funding_stage = request.GET.get('stage', '')
        min_team_size = request.GET.get('min_team', '')
        max_team_size = request.GET.get('max_team', '')
        
        # Build query
        queryset = StartupProfile.objects.filter(user__is_public=True, user__is_active=True)
        
        if query:
            queryset = queryset.filter(
                Q(startup_name__icontains=query) |
                Q(founder_name__icontains=query) |
                Q(bio__icontains=query) |
                Q(company_description__icontains=query)
            )
        
        if sector:
            queryset = queryset.filter(industry_sector=sector)
        
        if funding_stage:
            queryset = queryset.filter(funding_stage=funding_stage)
        
        if min_team_size:
            queryset = queryset.filter(team_size__gte=min_team_size)
        
        if max_team_size:
            queryset = queryset.filter(team_size__lte=max_team_size)
        
        # Pagination
        page = request.GET.get('page', 1)
        paginator = Paginator(queryset, 20)
        startups = paginator.get_page(page)
        
        serializer = StartupSearchSerializer(startups, many=True)
        return Response({
            'results': serializer.data,
            'count': paginator.count,
            'pages': paginator.num_pages,
            'current_page': page
        })

# ========== Connection Views ==========

class ConnectionView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Create a connection request"""
        if request.user.role == 'investor':
            startup_id = request.data.get('startup_id')
            if not startup_id:
                return Response({'error': 'startup_id is required'}, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                startup = User.objects.get(id=startup_id, role='startup')
            except User.DoesNotExist:
                return Response({'error': 'Startup not found'}, status=status.HTTP_404_NOT_FOUND)
            
            # Check if connection already exists
            if Connection.objects.filter(investor=request.user, startup=startup).exists():
                return Response({'error': 'Connection request already exists'}, status=status.HTTP_400_BAD_REQUEST)
            
            connection = Connection.objects.create(
                investor=request.user,
                startup=startup,
                message=request.data.get('message', '')
            )
            
        elif request.user.role == 'startup':
            investor_id = request.data.get('investor_id')
            if not investor_id:
                return Response({'error': 'investor_id is required'}, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                investor = User.objects.get(id=investor_id, role='investor')
            except User.DoesNotExist:
                return Response({'error': 'Investor not found'}, status=status.HTTP_404_NOT_FOUND)
            
            # Check if connection already exists
            if Connection.objects.filter(investor=investor, startup=request.user).exists():
                return Response({'error': 'Connection request already exists'}, status=status.HTTP_400_BAD_REQUEST)
            
            connection = Connection.objects.create(
                investor=investor,
                startup=request.user,
                message=request.data.get('message', '')
            )
        
        else:
            return Response({'error': 'Invalid user role'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ConnectionSerializer(connection)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def get(self, request):
        """Get user's connections"""
        if request.user.role == 'investor':
            connections = Connection.objects.filter(investor=request.user)
        elif request.user.role == 'startup':
            connections = Connection.objects.filter(startup=request.user)
        else:
            return Response({'error': 'Invalid user role'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ConnectionSerializer(connections, many=True)
        return Response(serializer.data)

class ConnectionActionView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, connection_id):
        """Accept or reject a connection request"""
        try:
            if request.user.role == 'investor':
                connection = Connection.objects.get(id=connection_id, investor=request.user)
            elif request.user.role == 'startup':
                connection = Connection.objects.get(id=connection_id, startup=request.user)
            else:
                return Response({'error': 'Invalid user role'}, status=status.HTTP_400_BAD_REQUEST)
        except Connection.DoesNotExist:
            return Response({'error': 'Connection not found'}, status=status.HTTP_404_NOT_FOUND)
        
        action = request.data.get('action')
        if action not in ['accept', 'reject']:
            return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
        
        if action == 'accept':
            connection.status = 'accepted'
        else:
            connection.status = 'rejected'
        
        connection.save()
        serializer = ConnectionSerializer(connection)
        return Response(serializer.data)

# ========== Message Views ==========

class MessageView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, connection_id):
        """Send a message in a connection"""
        try:
            if request.user.role == 'investor':
                connection = Connection.objects.get(id=connection_id, investor=request.user)
            elif request.user.role == 'startup':
                connection = Connection.objects.get(id=connection_id, startup=request.user)
            else:
                return Response({'error': 'Invalid user role'}, status=status.HTTP_400_BAD_REQUEST)
        except Connection.DoesNotExist:
            return Response({'error': 'Connection not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if connection.status != 'accepted':
            return Response({'error': 'Connection must be accepted to send messages'}, status=status.HTTP_400_BAD_REQUEST)
        
        content = request.data.get('content')
        if not content:
            return Response({'error': 'Message content is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        message = Message.objects.create(
            connection=connection,
            sender=request.user,
            content=content
        )
        
        serializer = MessageSerializer(message)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def get(self, request, connection_id):
        """Get messages in a connection"""
        try:
            if request.user.role == 'investor':
                connection = Connection.objects.get(id=connection_id, investor=request.user)
            elif request.user.role == 'startup':
                connection = Connection.objects.get(id=connection_id, startup=request.user)
            else:
                return Response({'error': 'Invalid user role'}, status=status.HTTP_400_BAD_REQUEST)
        except Connection.DoesNotExist:
            return Response({'error': 'Connection not found'}, status=status.HTTP_404_NOT_FOUND)
        
        messages = Message.objects.filter(connection=connection)
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

# ========== Dashboard Views ==========

class InvestorDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        # Get investor's profile and connections
        try:
            profile = request.user.investor_profile
            connections = Connection.objects.filter(investor=request.user)
            pending_connections = connections.filter(status='pending').count()
            accepted_connections = connections.filter(status='accepted').count()
            
            return Response({
                'profile': InvestorProfileSerializer(profile).data,
                'stats': {
                    'total_connections': connections.count(),
                    'pending_connections': pending_connections,
                    'accepted_connections': accepted_connections,
                    'portfolio_companies': profile.portfolio_companies,
                    'total_investments': str(profile.total_investments)
                }
            })
        except InvestorProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

class StartupDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsStartup]

    def get(self, request):
        # Get startup's profile and connections
        try:
            profile = request.user.startup_profile
            connections = Connection.objects.filter(startup=request.user)
            pending_connections = connections.filter(status='pending').count()
            accepted_connections = connections.filter(status='accepted').count()
            
            return Response({
                'profile': StartupProfileSerializer(profile).data,
                'stats': {
                    'total_connections': connections.count(),
                    'pending_connections': pending_connections,
                    'accepted_connections': accepted_connections,
                    'funding_raised': str(profile.funding_raised),
                    'funding_progress': profile.funding_progress
                }
            })
        except StartupProfile.DoesNotExist:
            return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

# ========== Utility Views ==========

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def protected_view(request):
    return Response({"message": "You are authenticated!"})

class ProtectedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"message": f"Hello, {request.user.username}! You are authenticated."})

def home(request):
    return HttpResponse("Welcome to InvestLink!")

class AdminOnlyView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response({"message": "Hello Admin!"})
