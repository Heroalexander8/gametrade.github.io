"""
Bazaar Gamer – Script de datos de prueba.
Uso: python seed.py
Credenciales de DEMOSTRACIÓN (no usar en producción):
  Admin:        admin@bazaargamer.com        / Admin1234
  Vendedor:     seller@bazaargamer.com       / Seller1234
  Comprador:    buyer@bazaargamer.com        / Buyer12345
  Distribuidor: distri.puno@bazaargamer.com  / Distri1234  (Red Andina Sur)
  Distribuidor: distri.lima@bazaargamer.com  / Distri1234  (Red Pacífico Norte)

Códigos de red de demostración (en la base solo se guarda su hash):
  Red Andina Sur      RD-ANDS-2026   (límite 5, expira 31/12/2027)
  Red Pacífico Norte  RD-PACN-4821   (límite 3, sin expiración)
"""
from datetime import datetime, timedelta, timezone
from dateutil.relativedelta import relativedelta

from app import create_app
from app.extensions import db
from app.models import *
from app.services.distribution_service import DistributionService

DEMO_REDES = [
    # nombre, región, país, límite, expiración, código demo
    ("Red Andina Sur", "Puno – Arequipa – Cusco", "PE", 5,
     datetime(2027, 12, 31, 23, 59, 59, tzinfo=timezone.utc), "RD-ANDS-2026"),
    ("Red Pacífico Norte", "Lima – Trujillo – Piura", "PE", 3, None, "RD-PACN-4821"),
]


def seed_db():
    app = create_app("development")
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ---- Roles ----
        roles = {}
        for name in ("buyer", "seller", "admin", "distribuidor"):
            r = Role(name=name)
            db.session.add(r)
            roles[name] = r
        db.session.flush()

        # ---- Plataformas ----
        platforms = {}
        for name in ("PS5", "Xbox Series X", "Nintendo Switch", "PC", "PS4", "Xbox One"):
            p = Platform(name=name)
            db.session.add(p)
            platforms[name] = p
        db.session.flush()

        # ---- Géneros ----
        genres = {}
        for name in ("Acción", "Aventura", "RPG", "Deportes", "Estrategia", "Terror", "Simulación", "Lucha"):
            g = Genre(name=name)
            db.session.add(g)
            genres[name] = g
        db.session.flush()

        # ---- Usuarios ----
        def make_user(username, email, password, country, role_names):
            u = User(username=username, email=email, country=country)
            u.set_password(password)
            for rn in role_names:
                u.roles.append(roles[rn])
            db.session.add(u)
            db.session.flush()
            profile = Profile(user_id=u.id, location=country)
            cart = Cart(user_id=u.id)
            db.session.add(profile)
            db.session.add(cart)
            return u

        admin_user  = make_user("admin_bg",   "admin@bazaargamer.com",  "Admin1234",  "MX", ["buyer", "seller", "admin"])
        seller1     = make_user("jugador_pro","seller@bazaargamer.com", "Seller1234", "ES", ["buyer", "seller"])
        seller2     = make_user("retrogamer", "retro@bazaargamer.com",  "Retro12345", "AR", ["buyer", "seller"])
        buyer1      = make_user("newplayer",  "buyer@bazaargamer.com",  "Buyer12345", "CO", ["buyer"])
        buyer2      = make_user("casual_gamer","casual@bazaargamer.com","Casual1234", "MX", ["buyer"])
        db.session.flush()

        # ---- Juegos ----
        def make_game(title, platform_name, genre_names, description=""):
            g = Game(
                title=title,
                platform_id=platforms[platform_name].id,
                description=description or f"Un excelente título de {platform_name}.",
            )
            g.genres = [genres[n] for n in genre_names]
            db.session.add(g)
            db.session.flush()
            return g

        games = [
            make_game("God of War Ragnarök", "PS5", ["Acción", "Aventura"], "Continúa la épica saga nórdica de Kratos y Atreus."),
            make_game("Elden Ring",           "PS5", ["RPG", "Acción"],    "Mundo abierto de FromSoftware con lore de G.R.R. Martin."),
            make_game("Halo Infinite",        "Xbox Series X", ["Acción"], "El regreso del Jefe Maestro en un open world."),
            make_game("Zelda TotK",           "Nintendo Switch", ["Aventura", "Acción"], "La continuación de Breath of the Wild."),
            make_game("FIFA 24",              "PS5", ["Deportes"],         "Fútbol definitivo con HyperMotion V."),
            make_game("Minecraft",            "PC",  ["Simulación", "Aventura"], "Construye y sobrevive en mundos infinitos."),
            make_game("Street Fighter 6",     "PS5", ["Lucha"],            "El rey de los juegos de lucha regresa."),
            make_game("Resident Evil 4 Remake","PS5",["Terror", "Acción"],"El remake del clásico survival horror."),
            make_game("Starcraft II",         "PC",  ["Estrategia"],       "El RTS definitivo de Blizzard."),
            make_game("The Last of Us Part I","PS5", ["Acción", "Aventura"],"Remake del aclamado juego de Naughty Dog."),
        ]

        # ---- Listings ----
        conditions = ["nuevo", "como_nuevo", "bueno", "aceptable"]
        prices = [59.99, 45.00, 39.99, 55.00, 29.99, 25.00, 49.99, 42.00, 15.00, 68.00]
        sellers_cycle = [seller1, seller1, seller2, seller2, admin_user,
                         seller1, seller2, seller1, seller2, admin_user]

        listings_created = []
        for i, (game, price, seller) in enumerate(zip(games, prices, sellers_cycle)):
            cond = conditions[i % 4]
            status = "active" if i < 8 else ("paused" if i == 8 else "active")
            listing = Listing(
                price=price,
                stock=max(1, 3 - i % 3),
                condition=cond,
                status=status,
                seller_id=seller.id,
                game_id=game.id,
            )
            db.session.add(listing)
            db.session.flush()
            # Imagen placeholder (se usa onerror en templates para mostrar placeholder)
            img = ListingImage(path="placeholder.png", position=0, listing_id=listing.id)
            db.session.add(img)
            listings_created.append(listing)

        # ---- Favoritos ----
        for listing in listings_created[:4]:
            db.session.add(Favorite(user_id=buyer1.id, listing_id=listing.id))
        db.session.flush()

        # ---- Conversación de ejemplo ----
        conv = Conversation(listing_id=listings_created[0].id)
        conv.participants.append(buyer1)
        conv.participants.append(seller1)
        db.session.add(conv)
        db.session.flush()

        db.session.add(Message(content="Hola, ¿sigue disponible?", conversation_id=conv.id, sender_id=buyer1.id))
        db.session.add(Message(content="¡Sí! Puedo enviarlo esta semana.", conversation_id=conv.id, sender_id=seller1.id))

        # ---- Oferta de ejemplo ----
        offer = Offer(buyer_id=buyer1.id, listing_id=listings_created[1].id, amount=38.00)
        db.session.add(offer)

        db.session.commit()

        # ---- Redes de distribución y distribuidores de demostración ----
        redes = []
        for nombre, region, pais, limite, expira, codigo in DEMO_REDES:
            red, _ = DistributionService.crear_red(nombre, region, pais, limite, expira, codigo=codigo)
            redes.append(red)

        def make_distribuidor(username, email, country, red):
            u = make_user(username, email, "Distri1234", country, ["buyer", "seller", "distribuidor"])
            u.red_id = red.id
            u.profile.bio = f"Distribuidor oficial de {red.nombre}."
            db.session.flush()
            db.session.add(CodigoRegistro(red_id=red.id, user_id=u.id, codigo_pista=red.codigo_pista))
            return u

        distri_puno = make_distribuidor("distri_puno", "distri.puno@bazaargamer.com", "PE", redes[0])
        distri_lima = make_distribuidor("distri_lima", "distri.lima@bazaargamer.com", "PE", redes[1])
        db.session.flush()

        # Publicaciones de los distribuidores
        dist_listings = []
        extra = [
            (distri_puno, games[0], 52.00, 6, "nuevo"),
            (distri_puno, games[5], 22.50, 10, "nuevo"),
            (distri_puno, games[3], 49.00, 4, "como_nuevo"),
            (distri_lima, games[2], 35.00, 5, "nuevo"),
            (distri_lima, games[4], 27.00, 8, "bueno"),
        ]
        for seller, game, price, stock, cond in extra:
            l = Listing(price=price, stock=stock, condition=cond, status="active",
                        seller_id=seller.id, game_id=game.id)
            db.session.add(l)
            db.session.flush()
            dist_listings.append(l)

        # Pedidos históricos (últimos meses) para que los paneles tengan datos
        now = datetime.now(timezone.utc)
        historico = [
            # (comprador, publicación, cantidad, meses atrás, estado)
            (buyer1, dist_listings[0], 1, 5, "delivered"),
            (buyer2, dist_listings[1], 2, 4, "delivered"),
            (buyer1, dist_listings[2], 1, 3, "delivered"),
            (buyer2, dist_listings[0], 1, 2, "shipped"),
            (buyer1, dist_listings[1], 3, 1, "delivered"),
            (buyer2, dist_listings[2], 1, 0, "paid"),
            (buyer1, dist_listings[3], 1, 2, "delivered"),
            (buyer2, dist_listings[4], 2, 1, "delivered"),
            (buyer1, dist_listings[3], 1, 0, "paid"),
            (buyer1, listings_created[0], 1, 1, "delivered"),
            (buyer2, listings_created[2], 1, 0, "paid"),
        ]
        for buyer, listing, qty, meses, estado in historico:
            fecha = now - relativedelta(months=meses) - timedelta(days=2)
            total = round(listing.price * qty, 2)
            order = Order(buyer_id=buyer.id, total=total, status=estado, created_at=fecha,
                          tracking_number="BG" + str(100000 + listing.id * 7 + meses) if estado in ("shipped", "delivered") else None)
            db.session.add(order)
            db.session.flush()
            db.session.add(OrderItem(order_id=order.id, listing_id=listing.id, quantity=qty, unit_price=listing.price))
            db.session.add(Payment(order_id=order.id, method="card", amount=total, status="completed"))

        db.session.commit()
        print("✅ Base de datos poblada con éxito.")
        print("   Admin:        admin@bazaargamer.com       / Admin1234")
        print("   Seller:       seller@bazaargamer.com      / Seller1234")
        print("   Buyer:        buyer@bazaargamer.com       / Buyer12345")
        print("   Distribuidor: distri.puno@bazaargamer.com / Distri1234 (Red Andina Sur)")
        print("   Distribuidor: distri.lima@bazaargamer.com / Distri1234 (Red Pacífico Norte)")
        print("   Códigos demo: RD-ANDS-2026 (Andina Sur) · RD-PACN-4821 (Pacífico Norte)")


if __name__ == "__main__":
    seed_db()
