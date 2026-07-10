from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('items/', views.items_list, name='items_list'),
    path('sign_up/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('accountLogin/accountHomepage/', views.accountHomepage, name='accountHomepage'),
    path('accountItem/itemData/', views.account_items_list, name='itemData'),
    path('account/', views.account_view, name='account'),
    path('registerAuction/', views.register_auction, name='registerAuction'),
    path('auctionView/', views.auction_detail, name='auctionView'),
    path('ranksystem1/', views.ranking_view, name='rankingsys1'),
    path('ranksystem2/', views.rank_page, name='rankingsys2'),
    path('accountrank1/', views.account_ranking_view, name='accranking1'),
    path('accountrank2/', views.account_rank_page, name='accranking2'),
    path('accountAuctionView/', views.account_auction_detail, name='accountAuctionView'),
    path('itemView/', views.viewItem, name='itemView'),
    path('accountItemView/', views.accountViewItem, name='accountItemView'),
    path('logout/', views.logout_view, name='logout'),
]
