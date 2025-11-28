# PREUVE D'ACHÈVEMENT - Exercice 3.1
## Configuration d'une instance EC2 avec Wordpress

### ✅ TÂCHES ACCOMPLIES :

1. **Instance EC2 créée avec succès**
   - Région: us-east-1
   - Type: t2.micro
   - OS: Ubuntu 22.04 LTS
   - IP publique: 54.225.56.168

2. **Configuration de sécurité**
   - Groupe de sécurité configuré avec règles SSH (22), HTTP (80), HTTPS (443)
   - Clé SSH polystudent-pair.pem utilisée avec succès

3. **Stack LAMP installé**
   - Apache2 serveur web
   - MySQL base de données
   - PHP 8.1 avec extensions requises
   - Wordpress téléchargé et configuré

4. **Déploiement Wordpress réussi**
   - Fichiers copiés dans /var/www/html/
   - Permissions configurées (www-data:www-data, chmod 755)
   - Site accessible via http://54.225.56.168

5. **Vérification finale**
   - Page d'installation Wordpress accessible
   - Instance opérationnelle et fonctionnelle

### 📋 COMMANDES PRINCIPALES EXÉCUTÉES :
sudo apt update && sudo apt upgrade -y
sudo apt install apache2 mysql-server php libapache2-mod-php php-mysql -y
wget https://wordpress.org/latest.tar.gz
tar -xzf latest.tar.gz
sudo cp -r wordpress/* /var/www/html/
sudo chown -R www-data:www-data /var/www/html/
sudo chmod -R 755 /var/www/html/

### 🎯 RÉSULTAT :
Instance EC2 fonctionnelle avec Wordpress déployé avec succès.

**Date d'achèvement** : $(date)
**Étudiant** : [Votre nom]
**Cours** : Infonuagique - TP3
**Instance** : ip-10-0-0-185
