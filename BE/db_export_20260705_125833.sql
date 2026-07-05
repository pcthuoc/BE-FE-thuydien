/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.6.23-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: 172.22.96.1    Database: iot_monitor
-- ------------------------------------------------------
-- Server version	12.2.2-MariaDB-ubu2404

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=193 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add content type',5,'add_contenttype'),(18,'Can change content type',5,'change_contenttype'),(19,'Can delete content type',5,'delete_contenttype'),(20,'Can view content type',5,'view_contenttype'),(21,'Can add session',6,'add_session'),(22,'Can change session',6,'change_session'),(23,'Can delete session',6,'delete_session'),(24,'Can view session',6,'view_session'),(25,'Can add profile',7,'add_profile'),(26,'Can change profile',7,'change_profile'),(27,'Can delete profile',7,'delete_profile'),(28,'Can view profile',7,'view_profile'),(29,'Can add station',8,'add_station'),(30,'Can change station',8,'change_station'),(31,'Can delete station',8,'delete_station'),(32,'Can view station',8,'view_station'),(33,'Can add Kênh Encoder',9,'add_encoderchannelconfig'),(34,'Can change Kênh Encoder',9,'change_encoderchannelconfig'),(35,'Can delete Kênh Encoder',9,'delete_encoderchannelconfig'),(36,'Can view Kênh Encoder',9,'view_encoderchannelconfig'),(37,'Can add IEC 62056 Sensor',10,'add_iec62056sensorconfig'),(38,'Can change IEC 62056 Sensor',10,'change_iec62056sensorconfig'),(39,'Can delete IEC 62056 Sensor',10,'delete_iec62056sensorconfig'),(40,'Can view IEC 62056 Sensor',10,'view_iec62056sensorconfig'),(41,'Can add Dữ liệu đo',11,'add_sensorreading'),(42,'Can change Dữ liệu đo',11,'change_sensorreading'),(43,'Can delete Dữ liệu đo',11,'delete_sensorreading'),(44,'Can view Dữ liệu đo',11,'view_sensorreading'),(45,'Can add Modbus TCP Sensor',12,'add_modbustcpsensorconfig'),(46,'Can change Modbus TCP Sensor',12,'change_modbustcpsensorconfig'),(47,'Can delete Modbus TCP Sensor',12,'delete_modbustcpsensorconfig'),(48,'Can view Modbus TCP Sensor',12,'view_modbustcpsensorconfig'),(49,'Can add Kênh Analog',13,'add_analogchannelconfig'),(50,'Can change Kênh Analog',13,'change_analogchannelconfig'),(51,'Can delete Kênh Analog',13,'delete_analogchannelconfig'),(52,'Can view Kênh Analog',13,'view_analogchannelconfig'),(53,'Can add RS485 Bus 2 Sensor',14,'add_rs485bus2sensorconfig'),(54,'Can change RS485 Bus 2 Sensor',14,'change_rs485bus2sensorconfig'),(55,'Can delete RS485 Bus 2 Sensor',14,'delete_rs485bus2sensorconfig'),(56,'Can view RS485 Bus 2 Sensor',14,'view_rs485bus2sensorconfig'),(57,'Can add RS485 Bus 1 Sensor',15,'add_rs485bus1sensorconfig'),(58,'Can change RS485 Bus 1 Sensor',15,'change_rs485bus1sensorconfig'),(59,'Can delete RS485 Bus 1 Sensor',15,'delete_rs485bus1sensorconfig'),(60,'Can view RS485 Bus 1 Sensor',15,'view_rs485bus1sensorconfig'),(61,'Can add Kênh Digital Input',16,'add_digitalinputconfig'),(62,'Can change Kênh Digital Input',16,'change_digitalinputconfig'),(63,'Can delete Kênh Digital Input',16,'delete_digitalinputconfig'),(64,'Can view Kênh Digital Input',16,'view_digitalinputconfig'),(65,'Can add interpolation row',17,'add_interpolationrow'),(66,'Can change interpolation row',17,'change_interpolationrow'),(67,'Can delete interpolation row',17,'delete_interpolationrow'),(68,'Can view interpolation row',17,'view_interpolationrow'),(69,'Can add interpolation table',18,'add_interpolationtable'),(70,'Can change interpolation table',18,'change_interpolationtable'),(71,'Can delete interpolation table',18,'delete_interpolationtable'),(72,'Can view interpolation table',18,'view_interpolationtable'),(73,'Can add station sensor',19,'add_stationsensor'),(74,'Can change station sensor',19,'change_stationsensor'),(75,'Can delete station sensor',19,'delete_stationsensor'),(76,'Can view station sensor',19,'view_stationsensor'),(77,'Can add calculated reading',20,'add_calculatedreading'),(78,'Can change calculated reading',20,'change_calculatedreading'),(79,'Can delete calculated reading',20,'delete_calculatedreading'),(80,'Can view calculated reading',20,'view_calculatedreading'),(81,'Can add calculated value',21,'add_calculatedvalue'),(82,'Can change calculated value',21,'change_calculatedvalue'),(83,'Can delete calculated value',21,'delete_calculatedvalue'),(84,'Can view calculated value',21,'view_calculatedvalue'),(85,'Can add Log truyền dữ liệu',22,'add_datatransmissionlog'),(86,'Can change Log truyền dữ liệu',22,'change_datatransmissionlog'),(87,'Can delete Log truyền dữ liệu',22,'delete_datatransmissionlog'),(88,'Can view Log truyền dữ liệu',22,'view_datatransmissionlog'),(89,'Can add Cấu hình truyền dữ liệu',23,'add_datatransmission'),(90,'Can change Cấu hình truyền dữ liệu',23,'change_datatransmission'),(91,'Can delete Cấu hình truyền dữ liệu',23,'delete_datatransmission'),(92,'Can view Cấu hình truyền dữ liệu',23,'view_datatransmission'),(93,'Can add Yếu tố truyền',24,'add_datatransmissionfactor'),(94,'Can change Yếu tố truyền',24,'change_datatransmissionfactor'),(95,'Can delete Yếu tố truyền',24,'delete_datatransmissionfactor'),(96,'Can view Yếu tố truyền',24,'view_datatransmissionfactor'),(97,'Can add Cài đặt chung',25,'add_sitesettings'),(98,'Can change Cài đặt chung',25,'change_sitesettings'),(99,'Can delete Cài đặt chung',25,'delete_sitesettings'),(100,'Can view Cài đặt chung',25,'view_sitesettings'),(101,'Can add site',26,'add_site'),(102,'Can change site',26,'change_site'),(103,'Can delete site',26,'delete_site'),(104,'Can view site',26,'view_site'),(105,'Can add Cấu hình site',27,'add_siteprofile'),(106,'Can change Cấu hình site',27,'change_siteprofile'),(107,'Can delete Cấu hình site',27,'delete_siteprofile'),(108,'Can view Cấu hình site',27,'view_siteprofile'),(109,'Can add Đã đọc',28,'add_notificationread'),(110,'Can change Đã đọc',28,'change_notificationread'),(111,'Can delete Đã đọc',28,'delete_notificationread'),(112,'Can view Đã đọc',28,'view_notificationread'),(113,'Can add Thông báo',29,'add_notification'),(114,'Can change Thông báo',29,'change_notification'),(115,'Can delete Thông báo',29,'delete_notification'),(116,'Can view Thông báo',29,'view_notification'),(117,'Can add watershed zone',30,'add_watershedzone'),(118,'Can change watershed zone',30,'change_watershedzone'),(119,'Can delete watershed zone',30,'delete_watershedzone'),(120,'Can view watershed zone',30,'view_watershedzone'),(121,'Can add weather forecast',31,'add_weatherforecast'),(122,'Can change weather forecast',31,'change_weatherforecast'),(123,'Can delete weather forecast',31,'delete_weatherforecast'),(124,'Can view weather forecast',31,'view_weatherforecast'),(125,'Can add crontab',32,'add_crontabschedule'),(126,'Can change crontab',32,'change_crontabschedule'),(127,'Can delete crontab',32,'delete_crontabschedule'),(128,'Can view crontab',32,'view_crontabschedule'),(129,'Can add interval',33,'add_intervalschedule'),(130,'Can change interval',33,'change_intervalschedule'),(131,'Can delete interval',33,'delete_intervalschedule'),(132,'Can view interval',33,'view_intervalschedule'),(133,'Can add periodic task',34,'add_periodictask'),(134,'Can change periodic task',34,'change_periodictask'),(135,'Can delete periodic task',34,'delete_periodictask'),(136,'Can view periodic task',34,'view_periodictask'),(137,'Can add periodic task track',35,'add_periodictasks'),(138,'Can change periodic task track',35,'change_periodictasks'),(139,'Can delete periodic task track',35,'delete_periodictasks'),(140,'Can view periodic task track',35,'view_periodictasks'),(141,'Can add solar event',36,'add_solarschedule'),(142,'Can change solar event',36,'change_solarschedule'),(143,'Can delete solar event',36,'delete_solarschedule'),(144,'Can view solar event',36,'view_solarschedule'),(145,'Can add clocked',37,'add_clockedschedule'),(146,'Can change clocked',37,'change_clockedschedule'),(147,'Can delete clocked',37,'delete_clockedschedule'),(148,'Can view clocked',37,'view_clockedschedule'),(149,'Can add Log reset cảm biến mưa',38,'add_rainfallresetlog'),(150,'Can change Log reset cảm biến mưa',38,'change_rainfallresetlog'),(151,'Can delete Log reset cảm biến mưa',38,'delete_rainfallresetlog'),(152,'Can view Log reset cảm biến mưa',38,'view_rainfallresetlog'),(153,'Can add Cấu hình tự động reset trạm',39,'add_stationautoreset'),(154,'Can change Cấu hình tự động reset trạm',39,'change_stationautoreset'),(155,'Can delete Cấu hình tự động reset trạm',39,'delete_stationautoreset'),(156,'Can view Cấu hình tự động reset trạm',39,'view_stationautoreset'),(157,'Can add Log auto-reset ESP',40,'add_autoresetlog'),(158,'Can change Log auto-reset ESP',40,'change_autoresetlog'),(159,'Can delete Log auto-reset ESP',40,'delete_autoresetlog'),(160,'Can view Log auto-reset ESP',40,'view_autoresetlog'),(161,'Can add precip forecast',41,'add_precipforecast'),(162,'Can change precip forecast',41,'change_precipforecast'),(163,'Can delete precip forecast',41,'delete_precipforecast'),(164,'Can view precip forecast',41,'view_precipforecast'),(165,'Can add Tổ máy trong lịch',42,'add_schedulerowunit'),(166,'Can change Tổ máy trong lịch',42,'change_schedulerowunit'),(167,'Can delete Tổ máy trong lịch',42,'delete_schedulerowunit'),(168,'Can view Tổ máy trong lịch',42,'view_schedulerowunit'),(169,'Can add Dòng lịch vận hành',43,'add_operationschedulerow'),(170,'Can change Dòng lịch vận hành',43,'change_operationschedulerow'),(171,'Can delete Dòng lịch vận hành',43,'delete_operationschedulerow'),(172,'Can view Dòng lịch vận hành',43,'view_operationschedulerow'),(173,'Can add Kế hoạch vận hành',44,'add_operationplan'),(174,'Can change Kế hoạch vận hành',44,'change_operationplan'),(175,'Can delete Kế hoạch vận hành',44,'delete_operationplan'),(176,'Can view Kế hoạch vận hành',44,'view_operationplan'),(177,'Can add Phiên truyền dữ liệu',45,'add_datatransmissionsession'),(178,'Can change Phiên truyền dữ liệu',45,'change_datatransmissionsession'),(179,'Can delete Phiên truyền dữ liệu',45,'delete_datatransmissionsession'),(180,'Can view Phiên truyền dữ liệu',45,'view_datatransmissionsession'),(181,'Can add Quy tắc cảnh báo',46,'add_alertrule'),(182,'Can change Quy tắc cảnh báo',46,'change_alertrule'),(183,'Can delete Quy tắc cảnh báo',46,'delete_alertrule'),(184,'Can view Quy tắc cảnh báo',46,'view_alertrule'),(185,'Can add Blacklisted Token',47,'add_blacklistedtoken'),(186,'Can change Blacklisted Token',47,'change_blacklistedtoken'),(187,'Can delete Blacklisted Token',47,'delete_blacklistedtoken'),(188,'Can view Blacklisted Token',47,'view_blacklistedtoken'),(189,'Can add Outstanding Token',48,'add_outstandingtoken'),(190,'Can change Outstanding Token',48,'change_outstandingtoken'),(191,'Can delete Outstanding Token',48,'delete_outstandingtoken'),(192,'Can view Outstanding Token',48,'view_outstandingtoken');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES (1,'pbkdf2_sha256$600000$dGrnZSXh5RvdvjU6Yqxvth$a5sUSyHnKlg161eiXKsybF3deUjy2nFmbFYn6ksIEww=','2026-07-04 22:20:29.820022',1,'pcthuoc','','','',1,1,'2026-03-29 16:08:17.635000'),(2,'pbkdf2_sha256$600000$lt17CS4CDgQYzniG6FaALe$GTlaLo0lxnL1tJzCSs3MBXfjcHYxZDE1XKAyGUsoIcU=','2026-03-29 18:39:31.359000',0,'pcthuoc1','','','',0,1,'2026-03-29 18:39:01.878000'),(3,'pbkdf2_sha256$600000$2nlM6jvPeqF5vVGAoLmLjk$nq88tSogMiXCgLTI0bVl/Ndysqo055Jck1KQHCGJUyE=',NULL,0,'testfe','','','',0,1,'2026-07-04 21:36:32.178496'),(4,'pbkdf2_sha256$600000$z4hxllwXxnQvPcnGxTBpLC$5U9uif3IwX/8+Pi/EVGS+miAF1sYRwz+aIpq9/c7yOA=',NULL,0,'test_viewer_rbac','','','',0,1,'2026-07-05 04:53:20.285029');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_celery_beat_clockedschedule`
--

DROP TABLE IF EXISTS `django_celery_beat_clockedschedule`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_celery_beat_clockedschedule` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `clocked_time` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_celery_beat_clockedschedule`
--

LOCK TABLES `django_celery_beat_clockedschedule` WRITE;
/*!40000 ALTER TABLE `django_celery_beat_clockedschedule` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_celery_beat_clockedschedule` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_celery_beat_crontabschedule`
--

DROP TABLE IF EXISTS `django_celery_beat_crontabschedule`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_celery_beat_crontabschedule` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `minute` varchar(240) NOT NULL,
  `hour` varchar(96) NOT NULL,
  `day_of_week` varchar(64) NOT NULL,
  `day_of_month` varchar(124) NOT NULL,
  `month_of_year` varchar(64) NOT NULL,
  `timezone` varchar(63) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_celery_beat_crontabschedule`
--

LOCK TABLES `django_celery_beat_crontabschedule` WRITE;
/*!40000 ALTER TABLE `django_celery_beat_crontabschedule` DISABLE KEYS */;
INSERT INTO `django_celery_beat_crontabschedule` VALUES (1,'0','4','*','*','*','Asia/Ho_Chi_Minh'),(2,'5','0','*','*','*','Asia/Ho_Chi_Minh'),(3,'*/15','*','*','*','*','Asia/Ho_Chi_Minh'),(4,'*/1','*','*','*','*','Asia/Ho_Chi_Minh'),(5,'*/60','*','*','*','*','Asia/Ho_Chi_Minh'),(6,'0','0','*','*','*','Asia/Ho_Chi_Minh');
/*!40000 ALTER TABLE `django_celery_beat_crontabschedule` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_celery_beat_intervalschedule`
--

DROP TABLE IF EXISTS `django_celery_beat_intervalschedule`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_celery_beat_intervalschedule` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `every` int(11) NOT NULL,
  `period` varchar(24) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_celery_beat_intervalschedule`
--

LOCK TABLES `django_celery_beat_intervalschedule` WRITE;
/*!40000 ALTER TABLE `django_celery_beat_intervalschedule` DISABLE KEYS */;
INSERT INTO `django_celery_beat_intervalschedule` VALUES (1,10,'seconds'),(2,5,'seconds');
/*!40000 ALTER TABLE `django_celery_beat_intervalschedule` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_celery_beat_periodictask`
--

DROP TABLE IF EXISTS `django_celery_beat_periodictask`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_celery_beat_periodictask` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `task` varchar(200) NOT NULL,
  `args` longtext NOT NULL,
  `kwargs` longtext NOT NULL,
  `queue` varchar(200) DEFAULT NULL,
  `exchange` varchar(200) DEFAULT NULL,
  `routing_key` varchar(200) DEFAULT NULL,
  `expires` datetime(6) DEFAULT NULL,
  `enabled` tinyint(1) NOT NULL,
  `last_run_at` datetime(6) DEFAULT NULL,
  `total_run_count` int(10) unsigned NOT NULL CHECK (`total_run_count` >= 0),
  `date_changed` datetime(6) NOT NULL,
  `description` longtext NOT NULL,
  `crontab_id` int(11) DEFAULT NULL,
  `interval_id` int(11) DEFAULT NULL,
  `solar_id` int(11) DEFAULT NULL,
  `one_off` tinyint(1) NOT NULL,
  `start_time` datetime(6) DEFAULT NULL,
  `priority` int(10) unsigned DEFAULT NULL CHECK (`priority` >= 0),
  `headers` longtext NOT NULL,
  `clocked_id` int(11) DEFAULT NULL,
  `expire_seconds` int(10) unsigned DEFAULT NULL CHECK (`expire_seconds` >= 0),
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  KEY `django_celery_beat_p_crontab_id_d3cba168_fk_django_ce` (`crontab_id`),
  KEY `django_celery_beat_p_interval_id_a8ca27da_fk_django_ce` (`interval_id`),
  KEY `django_celery_beat_p_solar_id_a87ce72c_fk_django_ce` (`solar_id`),
  KEY `django_celery_beat_p_clocked_id_47a69f82_fk_django_ce` (`clocked_id`),
  CONSTRAINT `django_celery_beat_p_clocked_id_47a69f82_fk_django_ce` FOREIGN KEY (`clocked_id`) REFERENCES `django_celery_beat_clockedschedule` (`id`),
  CONSTRAINT `django_celery_beat_p_crontab_id_d3cba168_fk_django_ce` FOREIGN KEY (`crontab_id`) REFERENCES `django_celery_beat_crontabschedule` (`id`),
  CONSTRAINT `django_celery_beat_p_interval_id_a8ca27da_fk_django_ce` FOREIGN KEY (`interval_id`) REFERENCES `django_celery_beat_intervalschedule` (`id`),
  CONSTRAINT `django_celery_beat_p_solar_id_a87ce72c_fk_django_ce` FOREIGN KEY (`solar_id`) REFERENCES `django_celery_beat_solarschedule` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_celery_beat_periodictask`
--

LOCK TABLES `django_celery_beat_periodictask` WRITE;
/*!40000 ALTER TABLE `django_celery_beat_periodictask` DISABLE KEYS */;
INSERT INTO `django_celery_beat_periodictask` VALUES (1,'celery.backend_cleanup','celery.backend_cleanup','[]','{}',NULL,NULL,NULL,NULL,1,'2026-05-26 14:55:30.805007',9,'2026-05-26 14:55:30.832171','',1,NULL,NULL,0,NULL,NULL,'{}',NULL,43200),(2,'fetch-weather-daily','station.tasks.fetch_weather_all_zones','[]','{}',NULL,NULL,NULL,NULL,1,NULL,0,'2026-05-26 14:55:30.706057','',2,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(4,'run-rainfall-task','station.tasks.run_rainfall_task','[]','{}',NULL,NULL,NULL,NULL,1,'2026-05-26 15:15:00.010739',162,'2026-05-26 15:15:10.070613','',3,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(5,'run-calculation-engine','station.tasks.run_calculation_engine','[]','{}',NULL,NULL,NULL,NULL,1,'2026-05-26 15:24:00.002528',2226,'2026-05-26 15:24:10.053615','',4,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(6,'auto-reset-stations','station.tasks.auto_reset_stations','[]','{}',NULL,NULL,NULL,NULL,0,NULL,0,'2026-05-14 03:03:29.833000','',5,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(7,'reset-rainfall-sensors','station.tasks.reset_rainfall_sensors','[]','{}',NULL,NULL,NULL,NULL,1,NULL,0,'2026-05-26 14:55:30.744526','',6,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(8,'retry-rainfall-reset','station.tasks.retry_rainfall_reset','[]','{}',NULL,NULL,NULL,NULL,1,'2026-05-26 15:24:00.010532',1203,'2026-05-26 15:24:10.047327','',4,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(9,'data-transmission-8','station.tasks.transmit_one_transmission','[]','{\"trans_id\": 8}',NULL,NULL,NULL,NULL,0,NULL,19,'2026-07-05 05:51:06.138157','',3,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL),(10,'data-transmission-9','station.tasks.transmit_one_transmission','[]','{\"trans_id\": 9}',NULL,NULL,NULL,NULL,0,NULL,3,'2026-07-05 05:51:06.116829','',5,NULL,NULL,0,NULL,NULL,'{}',NULL,NULL);
/*!40000 ALTER TABLE `django_celery_beat_periodictask` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_celery_beat_periodictasks`
--

DROP TABLE IF EXISTS `django_celery_beat_periodictasks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_celery_beat_periodictasks` (
  `ident` smallint(6) NOT NULL,
  `last_update` datetime(6) NOT NULL,
  PRIMARY KEY (`ident`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_celery_beat_periodictasks`
--

LOCK TABLES `django_celery_beat_periodictasks` WRITE;
/*!40000 ALTER TABLE `django_celery_beat_periodictasks` DISABLE KEYS */;
INSERT INTO `django_celery_beat_periodictasks` VALUES (1,'2026-07-05 05:51:06.139469');
/*!40000 ALTER TABLE `django_celery_beat_periodictasks` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_celery_beat_solarschedule`
--

DROP TABLE IF EXISTS `django_celery_beat_solarschedule`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_celery_beat_solarschedule` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `event` varchar(24) NOT NULL,
  `latitude` decimal(9,6) NOT NULL,
  `longitude` decimal(9,6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_celery_beat_solar_event_latitude_longitude_ba64999a_uniq` (`event`,`latitude`,`longitude`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_celery_beat_solarschedule`
--

LOCK TABLES `django_celery_beat_solarschedule` WRITE;
/*!40000 ALTER TABLE `django_celery_beat_solarschedule` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_celery_beat_solarschedule` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(3,'auth','group'),(2,'auth','permission'),(4,'auth','user'),(5,'contenttypes','contenttype'),(37,'django_celery_beat','clockedschedule'),(32,'django_celery_beat','crontabschedule'),(33,'django_celery_beat','intervalschedule'),(34,'django_celery_beat','periodictask'),(35,'django_celery_beat','periodictasks'),(36,'django_celery_beat','solarschedule'),(6,'sessions','session'),(26,'sites','site'),(46,'station','alertrule'),(13,'station','analogchannelconfig'),(40,'station','autoresetlog'),(20,'station','calculatedreading'),(21,'station','calculatedvalue'),(23,'station','datatransmission'),(24,'station','datatransmissionfactor'),(22,'station','datatransmissionlog'),(45,'station','datatransmissionsession'),(16,'station','digitalinputconfig'),(9,'station','encoderchannelconfig'),(10,'station','iec62056sensorconfig'),(17,'station','interpolationrow'),(18,'station','interpolationtable'),(12,'station','modbustcpsensorconfig'),(29,'station','notification'),(28,'station','notificationread'),(44,'station','operationplan'),(43,'station','operationschedulerow'),(41,'station','precipforecast'),(7,'station','profile'),(38,'station','rainfallresetlog'),(15,'station','rs485bus1sensorconfig'),(14,'station','rs485bus2sensorconfig'),(42,'station','schedulerowunit'),(11,'station','sensorreading'),(27,'station','siteprofile'),(25,'station','sitesettings'),(8,'station','station'),(39,'station','stationautoreset'),(19,'station','stationsensor'),(30,'station','watershedzone'),(31,'station','weatherforecast'),(47,'token_blacklist','blacklistedtoken'),(48,'token_blacklist','outstandingtoken');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=114 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-05-24 10:41:21.635443'),(2,'auth','0001_initial','2026-05-24 10:41:21.871263'),(3,'admin','0001_initial','2026-05-24 10:41:21.925507'),(4,'admin','0002_logentry_remove_auto_add','2026-05-24 10:41:21.931809'),(5,'admin','0003_logentry_add_action_flag_choices','2026-05-24 10:41:21.939584'),(6,'contenttypes','0002_remove_content_type_name','2026-05-24 10:41:21.983342'),(7,'auth','0002_alter_permission_name_max_length','2026-05-24 10:41:22.009082'),(8,'auth','0003_alter_user_email_max_length','2026-05-24 10:41:22.028276'),(9,'auth','0004_alter_user_username_opts','2026-05-24 10:41:22.035334'),(10,'auth','0005_alter_user_last_login_null','2026-05-24 10:41:22.058815'),(11,'auth','0006_require_contenttypes_0002','2026-05-24 10:41:22.062086'),(12,'auth','0007_alter_validators_add_error_messages','2026-05-24 10:41:22.068931'),(13,'auth','0008_alter_user_username_max_length','2026-05-24 10:41:22.086694'),(14,'auth','0009_alter_user_last_name_max_length','2026-05-24 10:41:22.105398'),(15,'auth','0010_alter_group_name_max_length','2026-05-24 10:41:22.122559'),(16,'auth','0011_update_proxy_permissions','2026-05-24 10:41:22.132339'),(17,'auth','0012_alter_user_first_name_max_length','2026-05-24 10:41:22.153414'),(18,'django_celery_beat','0001_initial','2026-05-24 10:41:22.239379'),(19,'django_celery_beat','0002_auto_20161118_0346','2026-05-24 10:41:22.275312'),(20,'django_celery_beat','0003_auto_20161209_0049','2026-05-24 10:41:22.293426'),(21,'django_celery_beat','0004_auto_20170221_0000','2026-05-24 10:41:22.298901'),(22,'django_celery_beat','0005_add_solarschedule_events_choices','2026-05-24 10:41:22.303008'),(23,'django_celery_beat','0006_auto_20180322_0932','2026-05-24 10:41:22.368911'),(24,'django_celery_beat','0007_auto_20180521_0826','2026-05-24 10:41:22.411032'),(25,'django_celery_beat','0008_auto_20180914_1922','2026-05-24 10:41:22.430027'),(26,'django_celery_beat','0006_auto_20180210_1226','2026-05-24 10:41:22.442161'),(27,'django_celery_beat','0006_periodictask_priority','2026-05-24 10:41:22.460497'),(28,'django_celery_beat','0009_periodictask_headers','2026-05-24 10:41:22.487723'),(29,'django_celery_beat','0010_auto_20190429_0326','2026-05-24 10:41:22.619205'),(30,'django_celery_beat','0011_auto_20190508_0153','2026-05-24 10:41:22.661865'),(31,'django_celery_beat','0012_periodictask_expire_seconds','2026-05-24 10:41:22.679741'),(32,'django_celery_beat','0013_auto_20200609_0727','2026-05-24 10:41:22.687269'),(33,'django_celery_beat','0014_remove_clockedschedule_enabled','2026-05-24 10:41:22.704028'),(34,'django_celery_beat','0015_edit_solarschedule_events_choices','2026-05-24 10:41:22.709789'),(35,'django_celery_beat','0016_alter_crontabschedule_timezone','2026-05-24 10:41:22.717946'),(36,'django_celery_beat','0017_alter_crontabschedule_month_of_year','2026-05-24 10:41:22.724592'),(37,'django_celery_beat','0018_improve_crontab_helptext','2026-05-24 10:41:22.732172'),(38,'django_celery_beat','0019_alter_periodictasks_options','2026-05-24 10:41:22.736467'),(39,'sessions','0001_initial','2026-05-24 10:41:22.763159'),(40,'sites','0001_initial','2026-05-24 10:41:22.773692'),(41,'sites','0002_alter_domain_unique','2026-05-24 10:41:22.790707'),(42,'station','0001_initial','2026-05-24 10:41:22.825704'),(43,'station','0002_station','2026-05-24 10:41:22.840659'),(44,'station','0003_sensorreading_rs485bus2sensorconfig_and_more','2026-05-24 10:41:23.193703'),(45,'station','0004_alter_analogchannelconfig_is_active_and_more','2026-05-24 10:41:23.235305'),(46,'station','0005_interpolationrow_interpolationtable_and_more','2026-05-24 10:41:23.308503'),(47,'station','0006_stationsensor_calculatedvalue_calculatedreading','2026-05-24 10:41:23.506685'),(48,'station','0007_seed_calculated_values','2026-05-24 10:41:23.613810'),(49,'station','0008_add_debug_mode','2026-05-24 10:41:23.641127'),(50,'station','0009_add_mqtt_password','2026-05-24 10:41:23.669593'),(51,'station','0010_datatransmission_datatransmissionfactor_and_more','2026-05-24 10:41:23.881243'),(52,'station','0011_sitesettings','2026-05-24 10:41:23.925381'),(53,'station','0012_siteprofile_delete_sitesettings','2026-05-24 10:41:23.995218'),(54,'station','0013_delete_siteprofile','2026-05-24 10:41:24.004039'),(55,'station','0014_force_is_active_true','2026-05-24 10:41:24.014282'),(56,'station','0015_add_channel_code_to_dynamic_sensors','2026-05-24 10:41:24.146820'),(57,'station','0016_populate_channel_codes','2026-05-24 10:41:24.176036'),(58,'station','0017_notification','2026-05-24 10:41:24.337456'),(59,'station','0018_add_watershed_zone','2026-05-24 10:41:24.349173'),(60,'station','0019_add_batch_id_to_sensor_reading','2026-05-24 10:41:24.390586'),(61,'station','0020_add_device_network_fields','2026-05-24 10:41:24.488690'),(62,'station','0021_add_device_wifi_password','2026-05-24 10:41:24.519850'),(63,'station','0022_add_ota_firmware_fields','2026-05-24 10:41:24.662855'),(64,'station','0023_change_unique_to_channel_code','2026-05-24 10:41:24.934724'),(65,'station','0024_replace_byte_word_order_with_register_order','2026-05-24 10:41:25.210485'),(66,'station','0025_weatherforecast_watershed_forecast_coords','2026-05-24 10:41:25.279365'),(67,'station','0026_siteprofile_calculation_settings','2026-05-24 10:41:25.303136'),(68,'station','0027_siteprofile','2026-05-24 10:41:25.369502'),(69,'station','0028_calculatedvalue_add_calc_fields','2026-05-24 10:41:25.519137'),(70,'station','0029_reseed_calculated_values','2026-05-24 10:41:25.556898'),(71,'station','0030_add_calc_interval_to_siteprofile','2026-05-24 10:41:25.588570'),(72,'station','0031_add_latest_snapshot_to_calculatedvalue','2026-05-24 10:41:25.624053'),(73,'station','0032_add_calc_group_to_calculatedvalue','2026-05-24 10:41:25.678293'),(74,'station','0033_add_factor_symbol_fields','2026-05-24 10:41:25.826037'),(75,'station','0034_seed_forecast_calculated_values','2026-05-24 10:41:25.872591'),(76,'station','0035_add_unit_transmission_objects_to_factor','2026-05-24 10:41:25.947962'),(77,'station','0036_add_rainfall_stations_to_siteprofile','2026-05-24 10:41:26.024642'),(78,'station','0037_add_rainfall_reset_log','2026-05-24 10:41:26.086997'),(79,'station','0038_add_last_snapshot_to_stationsensor','2026-05-24 10:41:26.153171'),(80,'station','0039_station_auto_reset','2026-05-24 10:41:26.199650'),(81,'station','0040_siteprofile_auto_reset_remove_stationautoreset','2026-05-24 10:41:26.311395'),(82,'station','0041_auto_reset_log','2026-05-24 10:41:26.356416'),(83,'station','0042_remove_xtx_xa_duplicates','2026-05-24 10:41:26.453107'),(84,'station','0043_watershed_forecast_coords_precision','2026-05-24 10:41:26.491145'),(85,'station','0044_alter_siteprofile_delta_t_seconds','2026-05-24 10:41:26.505807'),(86,'station','0045_alter_calculatedvalue_calc_method','2026-05-24 10:41:26.514673'),(87,'station','0046_alter_calculatedvalue_calc_method','2026-05-24 10:41:26.523383'),(88,'station','0047_create_rainfall_aggregate_cvs','2026-05-24 10:41:26.560717'),(89,'station','0048_add_plant_config_to_siteprofile','2026-05-24 10:41:26.840923'),(90,'station','0049_add_precipforecast','2026-05-24 10:41:26.885187'),(91,'station','0050_calculatedvalue_is_turbine','2026-05-24 10:41:26.940832'),(92,'station','0051_add_operation_models','2026-05-24 10:41:27.120743'),(93,'station','0052_fix_rainfall_cv_design','2026-05-24 10:41:27.210111'),(94,'station','0053_alter_calculatedvalue_calc_method','2026-05-24 10:41:27.220156'),(95,'station','0054_remove_factor_unique_together','2026-05-24 10:41:27.276606'),(96,'station','0055_datatransmission_protocol_type','2026-05-24 10:41:27.311267'),(97,'station','0056_add_datatransmissionsession','2026-05-24 10:41:27.438184'),(98,'station','0057_increase_sub_symbol_max_length','2026-05-25 02:37:02.237990'),(99,'station','0058_remove_protocol_type','2026-05-25 03:21:31.715274'),(100,'station','0059_alert_rule','2026-05-26 15:20:40.885894'),(101,'station','0060_alertrule_trigger_mode','2026-05-26 16:13:29.335426'),(102,'token_blacklist','0001_initial','2026-07-04 21:35:41.706391'),(103,'token_blacklist','0002_outstandingtoken_jti_hex','2026-07-04 21:35:41.731262'),(104,'token_blacklist','0003_auto_20171017_2007','2026-07-04 21:35:41.811162'),(105,'token_blacklist','0004_auto_20171017_2013','2026-07-04 21:35:41.852535'),(106,'token_blacklist','0005_remove_outstandingtoken_jti','2026-07-04 21:35:41.876991'),(107,'token_blacklist','0006_auto_20171017_2113','2026-07-04 21:35:41.902252'),(108,'token_blacklist','0007_auto_20171017_2214','2026-07-04 21:35:42.045992'),(109,'token_blacklist','0008_migrate_to_bigautofield','2026-07-04 21:35:42.209986'),(110,'token_blacklist','0010_fix_migrate_to_bigautofield','2026-07-04 21:35:42.248406'),(111,'token_blacklist','0011_linearizes_history','2026-07-04 21:35:42.252912'),(112,'token_blacklist','0012_alter_outstandingtoken_user','2026-07-04 21:35:42.287116'),(113,'token_blacklist','0013_alter_blacklistedtoken_options_and_more','2026-07-04 21:35:42.309808');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_site`
--

DROP TABLE IF EXISTS `django_site`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_site` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `domain` varchar(100) NOT NULL,
  `name` varchar(50) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_site_domain_a2e37b91_uniq` (`domain`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_site`
--

LOCK TABLES `django_site` WRITE;
/*!40000 ALTER TABLE `django_site` DISABLE KEYS */;
INSERT INTO `django_site` VALUES (1,'localhost:8000','Thủy điện Nậm Xây Luông 3');
/*!40000 ALTER TABLE `django_site` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_alertrule`
--

DROP TABLE IF EXISTS `station_alertrule`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_alertrule` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `source_type` varchar(10) NOT NULL,
  `condition` varchar(2) NOT NULL,
  `threshold` decimal(20,6) NOT NULL,
  `level` varchar(10) NOT NULL,
  `message` longtext NOT NULL,
  `cooldown_minutes` int(10) unsigned NOT NULL CHECK (`cooldown_minutes` >= 0),
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `source_calculated_id` bigint(20) DEFAULT NULL,
  `source_sensor_id` bigint(20) DEFAULT NULL,
  `last_fired_at` datetime(6) DEFAULT NULL,
  `last_state` tinyint(1) DEFAULT NULL,
  `notify_recovery` tinyint(1) NOT NULL,
  `trigger_mode` varchar(10) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `station_alertrule_created_by_id_908008a5_fk_auth_user_id` (`created_by_id`),
  KEY `station_alertrule_source_calculated_id_8cc22cc7_fk_station_c` (`source_calculated_id`),
  KEY `station_alertrule_source_sensor_id_eb1726d6_fk_station_s` (`source_sensor_id`),
  CONSTRAINT `station_alertrule_created_by_id_908008a5_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `station_alertrule_source_calculated_id_8cc22cc7_fk_station_c` FOREIGN KEY (`source_calculated_id`) REFERENCES `station_calculatedvalue` (`id`),
  CONSTRAINT `station_alertrule_source_sensor_id_eb1726d6_fk_station_s` FOREIGN KEY (`source_sensor_id`) REFERENCES `station_stationsensor` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_alertrule`
--

LOCK TABLES `station_alertrule` WRITE;
/*!40000 ALTER TABLE `station_alertrule` DISABLE KEYS */;
INSERT INTO `station_alertrule` VALUES (1,'Máy phát MF1 bật/tắt','calc','>',1.000000,'warning','Máy phát MF1 vừa BẬT — công suất vượt 1 MW',5,1,'2026-05-26 16:31:28.260251','2026-05-26 16:31:28.260277',1,9,NULL,NULL,NULL,1,'edge');
/*!40000 ALTER TABLE `station_alertrule` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_analogchannelconfig`
--

DROP TABLE IF EXISTS `station_analogchannelconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_analogchannelconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `channel_code` varchar(5) NOT NULL,
  `display_name` varchar(100) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_analogchannelcon_station_id_channel_code_54575e32_uniq` (`station_id`,`channel_code`),
  CONSTRAINT `station_analogchanne_station_id_4e4b26bf_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=137 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_analogchannelconfig`
--

LOCK TABLES `station_analogchannelconfig` WRITE;
/*!40000 ALTER TABLE `station_analogchannelconfig` DISABLE KEYS */;
INSERT INTO `station_analogchannelconfig` VALUES (113,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A1','',17),(114,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A2','',17),(115,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A3','',17),(116,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A4','',17),(117,'m','interpolation_2point',1.000000,2857.000000,959.408900,2090.000000,951.766000,1,'A5','Z_Thuongluu',17),(118,'o','weight',NULL,NULL,NULL,NULL,NULL,0,'A6','',17),(119,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A7','',17),(120,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A8','',17),(121,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A1','',18),(122,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A2','',18),(123,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A3','',18),(124,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A4','',18),(125,'m','interpolation_2point',NULL,5000.000000,815.600000,0.000000,800.000000,1,'A5','Z_Haluu',18),(126,'','weight',3.000000,NULL,NULL,NULL,NULL,0,'A6','',18),(127,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A7','',18),(128,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A8','',18),(129,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A1','',19),(130,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A2','',19),(131,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A3','',19),(132,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A4','',19),(133,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A5','',19),(134,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A6','',19),(135,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A7','',19),(136,'','weight',NULL,NULL,NULL,NULL,NULL,0,'A8','',19);
/*!40000 ALTER TABLE `station_analogchannelconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_calculatedvalue`
--

DROP TABLE IF EXISTS `station_calculatedvalue`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_calculatedvalue` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(50) NOT NULL,
  `name` varchar(200) NOT NULL,
  `unit` varchar(50) NOT NULL,
  `display_group` varchar(100) NOT NULL,
  `display_order` int(11) NOT NULL,
  `calc_method` varchar(20) NOT NULL,
  `formula` varchar(500) NOT NULL,
  `color` varchar(20) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `interpolation_table_id` bigint(20) DEFAULT NULL,
  `secondary_sensor_id` bigint(20) DEFAULT NULL,
  `source_sensor_id` bigint(20) DEFAULT NULL,
  `secondary_calculated_id` bigint(20) DEFAULT NULL,
  `source_calculated_id` bigint(20) DEFAULT NULL,
  `latest_measured_at` datetime(6) DEFAULT NULL,
  `latest_value` decimal(20,6) DEFAULT NULL,
  `calc_group` varchar(50) NOT NULL,
  `is_turbine` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `station_calculatedva_interpolation_table__0b6520fa_fk_station_i` (`interpolation_table_id`),
  KEY `station_calculatedva_secondary_sensor_id_297d18ca_fk_station_s` (`secondary_sensor_id`),
  KEY `station_calculatedva_source_sensor_id_adbd89f4_fk_station_s` (`source_sensor_id`),
  KEY `station_calculatedva_secondary_calculated_821511fa_fk_station_c` (`secondary_calculated_id`),
  KEY `station_calculatedva_source_calculated_id_71a28835_fk_station_c` (`source_calculated_id`),
  CONSTRAINT `station_calculatedva_interpolation_table__0b6520fa_fk_station_i` FOREIGN KEY (`interpolation_table_id`) REFERENCES `station_interpolationtable` (`id`),
  CONSTRAINT `station_calculatedva_secondary_calculated_821511fa_fk_station_c` FOREIGN KEY (`secondary_calculated_id`) REFERENCES `station_calculatedvalue` (`id`),
  CONSTRAINT `station_calculatedva_secondary_sensor_id_297d18ca_fk_station_s` FOREIGN KEY (`secondary_sensor_id`) REFERENCES `station_stationsensor` (`id`),
  CONSTRAINT `station_calculatedva_source_calculated_id_71a28835_fk_station_c` FOREIGN KEY (`source_calculated_id`) REFERENCES `station_calculatedvalue` (`id`),
  CONSTRAINT `station_calculatedva_source_sensor_id_adbd89f4_fk_station_s` FOREIGN KEY (`source_sensor_id`) REFERENCES `station_stationsensor` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_calculatedvalue`
--

LOCK TABLES `station_calculatedvalue` WRITE;
/*!40000 ALTER TABLE `station_calculatedvalue` DISABLE KEYS */;
INSERT INTO `station_calculatedvalue` VALUES (1,'Q_vao_ho','Q vào - Hồ chứa','m³/s','LƯU LƯỢNG VÀO',1,'balance','','primary',1,'2026-03-30 04:07:42.686000','2026-03-30 04:07:42.686000',NULL,NULL,NULL,NULL,5,'2026-05-26 15:25:00.000000',0.462222,'',0),(2,'Q_vao_tbt','Q vào tbt - Hồ chứa','m³/s','LƯU LƯỢNG VÀO',2,'moving_avg','','primary',1,'2026-03-30 04:07:42.707000','2026-04-28 10:21:46.039000',8,NULL,NULL,NULL,1,'2026-05-26 15:25:00.000000',0.462222,'',0),(3,'Q_vao_dubao','Q vào dự báo - Hồ chứa','m³/s','LƯU LƯỢNG VÀO',3,'formula','','primary',1,'2026-03-30 04:07:42.708000','2026-03-30 04:07:42.708000',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'',0),(4,'Z_ho','Hồ chứa','m','MỰC NƯỚC - DUNG TÍCH',1,'direct','','success',1,'2026-03-30 04:07:42.709000','2026-05-10 02:25:40.240000',NULL,NULL,40,NULL,NULL,'2026-05-26 15:25:00.000000',968.430200,'',0),(5,'V_ho','V - Hồ chứa','m³','MỰC NƯỚC - DUNG TÍCH',2,'interpolation','','success',1,'2026-03-30 04:07:42.710000','2026-05-10 02:25:57.439000',5,NULL,40,NULL,NULL,'2026-05-26 15:25:00.000000',2548832.000000,'',0),(6,'Z_haluu','Hạ lưu','m','MỰC NƯỚC - DUNG TÍCH',3,'direct','','success',1,'2026-03-30 04:07:42.711000','2026-05-10 02:26:31.186000',NULL,NULL,41,NULL,NULL,'2026-05-26 15:25:00.000000',807.307300,'',0),(7,'Mua_1','Mưa trạm 1','mm','MƯA LƯU VỰC 24H',1,'direct','','warning',1,'2026-03-30 04:07:42.713000','2026-05-10 02:24:59.866000',NULL,NULL,43,NULL,NULL,'2026-05-26 15:15:00.000000',0.000000,'rainfall',0),(8,'Mua_2','Mưa trạm 2','mm','MƯA LƯU VỰC 24H',2,'direct','','warning',1,'2026-03-30 04:07:42.714000','2026-05-10 02:25:09.816000',NULL,NULL,44,NULL,NULL,'2026-04-20 06:00:00.000000',0.000000,'rainfall',0),(9,'Q_H1','Q - H1','m³/s','LƯU LƯỢNG QUA NHÀ MÁY',1,'interpolation','','info',1,'2026-03-30 04:07:42.715000','2026-05-10 02:23:16.216000',8,NULL,45,NULL,NULL,'2026-05-26 15:25:00.000000',5.585623,'',1),(10,'Q_H2','Q - H2','m³/s','LƯU LƯỢNG QUA NHÀ MÁY',2,'interpolation','','info',1,'2026-03-30 04:07:42.716000','2026-05-10 02:23:26.386000',8,NULL,47,NULL,NULL,'2026-05-26 15:25:00.000000',5.588189,'',1),(11,'Q_tran_td','Tràn tự do','m³/s','LƯU LƯỢNG XẢ',1,'interpolation','','danger',1,'2026-03-30 04:07:42.717000','2026-05-10 02:24:12.449000',6,NULL,40,NULL,NULL,'2026-05-26 15:25:00.000000',0.000000,'',0),(14,'A_XTT_tt','Độ mở XTT','m','XẢ TỐI THIỂU',1,'direct','','danger',1,'2026-03-30 04:07:42.720000','2026-05-10 02:27:06.779000',NULL,NULL,42,NULL,NULL,'2026-05-26 15:25:00.000000',0.138000,'',0),(15,'Q_XTT_tt','XTT','m³/s','XẢ TỐI THIỂU',2,'interpolation','','danger',1,'2026-03-30 04:07:42.721000','2026-05-10 02:27:35.437000',2,42,40,NULL,NULL,'2026-05-26 15:25:00.000000',0.637803,'',0),(16,'Q_phat','Q phát','m³/s','LƯU LƯỢNG QUA NHÀ MÁY',3,'sum','Q_H1,Q_H2','info',1,'2026-04-17 06:32:08.152000','2026-05-10 02:22:50.305000',NULL,NULL,NULL,NULL,NULL,'2026-05-26 15:25:00.000000',11.173811,'',0),(17,'Q_xa','Q xả tổng','m³/s','LƯU LƯỢNG XẢ',4,'formula','v1 + v2','danger',1,'2026-04-17 06:32:08.156000','2026-04-17 07:47:13.228000',NULL,NULL,NULL,15,11,'2026-05-26 15:25:00.000000',0.637803,'',0),(18,'Q_haluu','Q hạ du','m³/s','LƯU LƯỢNG XẢ',5,'formula','v1 + v2','danger',1,'2026-04-17 06:32:08.157000','2026-04-17 07:47:57.966000',NULL,NULL,NULL,17,16,'2026-05-26 15:25:00.000000',11.811614,'',0),(19,'Q_haluu_dubao','Q hạ lưu dự báo','m³/s','LƯU LƯỢNG VÀO',4,'formula','','primary',1,'2026-04-20 04:16:40.025000','2026-04-20 04:16:40.025000',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'',0),(20,'Z_ho_dubao','Mực nước hồ chứa dự báo','m','MỰC NƯỚC - DUNG TÍCH',4,'formula','','success',1,'2026-04-20 04:16:40.039000','2026-04-20 04:16:40.039000',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'',0),(21,'Z_haluu_dubao','Mực nước hạ lưu dự báo','m','MỰC NƯỚC - DUNG TÍCH',5,'formula','','success',1,'2026-04-20 04:16:40.039000','2026-04-20 04:16:40.039000',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'',0),(22,'V_haluu','Dung tích hạ lưu','m³','MỰC NƯỚC - DUNG TÍCH',6,'formula','','success',1,'2026-04-20 04:16:40.040000','2026-04-20 04:16:40.040000',NULL,NULL,NULL,NULL,NULL,NULL,NULL,'',0),(28,'Mua_tong','Tổng tích lũy mưa lưu vực','mm','MƯA LƯU VỰC 24H',10,'sum','Mua_1,Mua_2','info',1,'2026-05-08 05:48:33.143000','2026-05-10 02:24:45.893000',NULL,NULL,NULL,NULL,NULL,'2026-05-26 15:15:00.000000',0.000000,'rainfall',0),(29,'Mua_cv','Mưa lưu vực','mm','MƯA LƯU VỰC 24H',11,'rainfall_avg','Mua_1,Mua_2','primary',1,'2026-05-08 07:30:39.388000','2026-05-08 07:30:39.388000',NULL,NULL,NULL,NULL,NULL,'2026-05-26 15:15:00.000000',0.000000,'rainfall',0);
/*!40000 ALTER TABLE `station_calculatedvalue` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_datatransmission`
--

DROP TABLE IF EXISTS `station_datatransmission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_datatransmission` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `receiver_type` varchar(32) NOT NULL,
  `province_code` varchar(10) NOT NULL,
  `plant_symbol` varchar(100) NOT NULL,
  `endpoint_url` varchar(500) NOT NULL,
  `username` varchar(100) NOT NULL,
  `password` varchar(200) NOT NULL,
  `interval_minutes` int(10) unsigned NOT NULL CHECK (`interval_minutes` >= 0),
  `delay_minutes` int(10) unsigned NOT NULL CHECK (`delay_minutes` >= 0),
  `is_active` tinyint(1) NOT NULL,
  `last_transmission_at` datetime(6) DEFAULT NULL,
  `last_transmission_status` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `station_datatransmis_station_id_1c2bd78c_fk_station_s` (`station_id`),
  CONSTRAINT `station_datatransmis_station_id_1c2bd78c_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_datatransmission`
--

LOCK TABLES `station_datatransmission` WRITE;
/*!40000 ALTER TABLE `station_datatransmission` DISABLE KEYS */;
INSERT INTO `station_datatransmission` VALUES (8,'Thủy điện Nậm Xây Luông 3','CUC_TNN','LCa','THUYDIENNAMXAYLUONG3','https://gstnn.monre.gov.vn:8443/input/TNN_REST_INPUT?DATA=','thuydiennamxayluong3','HIN1cXz6Tm',15,0,0,'2026-05-25 06:15:00.220075',1,'2026-05-20 06:56:40.213000','2026-05-25 10:07:32.494012',19),(9,'Thủy điện Nậm Xây Luông 3','BO_CONG_THUONG','LCa','THUYDIENNAMXAYLUONG3','https://thuydienvietnam.vn/jaxrs/api/savequantrac','ctyhathanh','abcd@1234',60,0,0,'2026-05-25 03:00:00.324914',0,'2026-05-25 02:34:27.436148','2026-05-25 10:07:28.230802',19);
/*!40000 ALTER TABLE `station_datatransmission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_datatransmissionfactor`
--

DROP TABLE IF EXISTS `station_datatransmissionfactor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_datatransmissionfactor` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `factor_type` varchar(20) NOT NULL,
  `data_type` varchar(20) NOT NULL,
  `status` varchar(10) NOT NULL,
  `calculated_value_id` bigint(20) DEFAULT NULL,
  `station_sensor_id` bigint(20) DEFAULT NULL,
  `transmission_id` bigint(20) NOT NULL,
  `data_format` varchar(20) NOT NULL,
  `last_connected_at` datetime(6) DEFAULT NULL,
  `latitude` decimal(12,4) DEFAULT NULL,
  `longitude` decimal(12,4) DEFAULT NULL,
  `sub_symbol` varchar(50) NOT NULL,
  `symbol` varchar(100) NOT NULL,
  `symbol_type` varchar(30) NOT NULL,
  `transmission_objects` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`transmission_objects`)),
  `unit` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `station_datatransmis_calculated_value_id_e11305cc_fk_station_c` (`calculated_value_id`),
  KEY `station_datatransmis_station_sensor_id_1e8c5711_fk_station_s` (`station_sensor_id`),
  KEY `station_datatransmissionfactor_transmission_id_78a9df71` (`transmission_id`),
  CONSTRAINT `station_datatransmis_calculated_value_id_e11305cc_fk_station_c` FOREIGN KEY (`calculated_value_id`) REFERENCES `station_calculatedvalue` (`id`),
  CONSTRAINT `station_datatransmis_station_sensor_id_1e8c5711_fk_station_s` FOREIGN KEY (`station_sensor_id`) REFERENCES `station_stationsensor` (`id`),
  CONSTRAINT `station_datatransmis_transmission_id_78a9df71_fk_station_d` FOREIGN KEY (`transmission_id`) REFERENCES `station_datatransmission` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_datatransmissionfactor`
--

LOCK TABLES `station_datatransmissionfactor` WRITE;
/*!40000 ALTER TABLE `station_datatransmissionfactor` DISABLE KEYS */;
INSERT INTO `station_datatransmissionfactor` VALUES (9,'','instant','live',15,NULL,8,'calculation','2026-05-25 06:15:00.090344',NULL,NULL,'','DCTT','LUULUONG','[\"XTT\"]','m³/s'),(15,'','instant','live',4,NULL,8,'calculation','2026-05-25 06:15:00.090344',NULL,NULL,'','THUONGLUU','MUCNUOC','[\"HO_CHUA\"]','m'),(16,'','instant','live',11,NULL,8,'calculation','2026-05-25 06:15:00.090344',NULL,NULL,'','QUATRAN','LUULUONG','[\"TRAN_TU_DO\"]','m³/s'),(17,'','instant','live',16,NULL,8,'calculation','2026-05-25 06:15:00.090344',NULL,NULL,'','NHAMAY','LUULUONG','[\"Q\"]','m³/s'),(18,'','instant','live',4,NULL,9,'observation',NULL,NULL,NULL,'04f8ac69-70a3-443a-a603-3bc0d762aded','MUCNUOCHO','MUCNUOC','[\"HO_CHUA\"]','m'),(19,'','instant','live',5,NULL,9,'observation',NULL,NULL,NULL,'e5696c2d-b8b3-4c40-8246-55b7d2456721','DUNGTICH','DUNGTICH','[\"HO_CHUA\"]','triệu m³'),(20,'','instant','live',1,NULL,9,'observation',NULL,NULL,NULL,'9f1b81c9-9f6c-446b-9d08-14fb32231868','QDEN','LUULUONGVAO','[\"HO_CHUA\"]','m³/s'),(21,'','instant','live',11,NULL,9,'observation',NULL,NULL,NULL,'8f8cc29e-2cc3-4d7f-9161-ea6ec0218b18','LUULUONGTRANTUDO','LUULUONG','[\"TRAN_TU_DO\"]','m³/s'),(22,'','instant','live',16,NULL,9,'observation',NULL,NULL,NULL,'af58f54d-b39e-4b02-8f1b-ad40da4d258c','LUULUONGTHUYDIEN','LUULUONG','[\"Q\"]','m³/s'),(23,'','instant','live',15,NULL,9,'observation',NULL,NULL,NULL,'37d608ab-cb52-4576-bf84-6fc727d56a80','LUULUONGDONGCHAYTOITHIEU','LUULUONG','[\"XTT\"]','m³/s'),(24,'','instant','live',18,NULL,9,'observation',NULL,NULL,NULL,'a36bdbf6-debe-4ddc-a4cd-53867213fdd5','LUULUONGHADU','LUULUONG','[\"HA_LUU\"]','m³/s');
/*!40000 ALTER TABLE `station_datatransmissionfactor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_digitalinputconfig`
--

DROP TABLE IF EXISTS `station_digitalinputconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_digitalinputconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `channel_code` varchar(5) NOT NULL,
  `display_name` varchar(100) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_digitalinputconfig_station_id_channel_code_ad565c53_uniq` (`station_id`,`channel_code`),
  CONSTRAINT `station_digitalinput_station_id_d80c04a0_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_digitalinputconfig`
--

LOCK TABLES `station_digitalinputconfig` WRITE;
/*!40000 ALTER TABLE `station_digitalinputconfig` DISABLE KEYS */;
INSERT INTO `station_digitalinputconfig` VALUES (15,'mm','weight',0.200000,NULL,NULL,NULL,NULL,1,'DI1','Domua02',17),(16,'','weight',NULL,NULL,NULL,NULL,NULL,0,'DI1','',18),(17,'mm','weight',0.200000,NULL,NULL,NULL,NULL,1,'DI1','Domua01',19);
/*!40000 ALTER TABLE `station_digitalinputconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_encoderchannelconfig`
--

DROP TABLE IF EXISTS `station_encoderchannelconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_encoderchannelconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `channel_code` varchar(5) NOT NULL,
  `display_name` varchar(100) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_encoderchannelco_station_id_channel_code_860ace6c_uniq` (`station_id`,`channel_code`),
  CONSTRAINT `station_encoderchann_station_id_b7cdc5ea_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=35 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_encoderchannelconfig`
--

LOCK TABLES `station_encoderchannelconfig` WRITE;
/*!40000 ALTER TABLE `station_encoderchannelconfig` DISABLE KEYS */;
INSERT INTO `station_encoderchannelconfig` VALUES (29,'m','interpolation_2point',1.000000,20000.000000,0.600000,0.000000,0.138000,1,'E1','H_Cuaxa',17),(30,'','weight',NULL,NULL,NULL,NULL,NULL,0,'E2','',17),(31,'','weight',NULL,NULL,NULL,NULL,NULL,0,'E1','',18),(32,'','weight',NULL,NULL,NULL,NULL,NULL,0,'E2','',18),(33,'','weight',NULL,NULL,NULL,NULL,NULL,0,'E1','',19),(34,'','weight',NULL,NULL,NULL,NULL,NULL,0,'E2','',19);
/*!40000 ALTER TABLE `station_encoderchannelconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_iec62056sensorconfig`
--

DROP TABLE IF EXISTS `station_iec62056sensorconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_iec62056sensorconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `sensor_name` varchar(100) NOT NULL,
  `baudrate` int(10) unsigned NOT NULL CHECK (`baudrate` >= 0),
  `parity` varchar(1) NOT NULL,
  `stopbits` smallint(5) unsigned NOT NULL CHECK (`stopbits` >= 0),
  `meter_address` varchar(50) NOT NULL,
  `protocol_mode` varchar(1) NOT NULL,
  `obis_code` varchar(30) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  `channel_code` varchar(10) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_iec62056sensorco_station_id_channel_code_f84a2329_uniq` (`station_id`,`channel_code`),
  KEY `station_iec62056sensorconfig_station_id_7c6ef7a7` (`station_id`),
  CONSTRAINT `station_iec62056sens_station_id_7c6ef7a7_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_iec62056sensorconfig`
--

LOCK TABLES `station_iec62056sensorconfig` WRITE;
/*!40000 ALTER TABLE `station_iec62056sensorconfig` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_iec62056sensorconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_interpolationrow`
--

DROP TABLE IF EXISTS `station_interpolationrow`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_interpolationrow` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `x_value` decimal(20,6) NOT NULL,
  `y_value` decimal(20,6) DEFAULT NULL,
  `z_value` decimal(20,6) NOT NULL,
  `table_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `station_int_table_i_7b0917_idx` (`table_id`,`x_value`),
  CONSTRAINT `station_interpolatio_table_id_cba142d0_fk_station_i` FOREIGN KEY (`table_id`) REFERENCES `station_interpolationtable` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=435 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_interpolationrow`
--

LOCK TABLES `station_interpolationrow` WRITE;
/*!40000 ALTER TABLE `station_interpolationrow` DISABLE KEYS */;
INSERT INTO `station_interpolationrow` VALUES (1,970.000000,NULL,0.000000,6),(2,970.200000,NULL,10.440000,6),(3,970.400000,NULL,29.520000,6),(4,970.600000,NULL,54.220000,6),(5,970.800000,NULL,83.480000,6),(6,971.000000,NULL,116.670000,6),(7,971.200000,NULL,153.360000,6),(8,971.400000,NULL,193.260000,6),(9,971.600000,NULL,236.120000,6),(10,971.800000,NULL,281.750000,6),(11,972.000000,NULL,329.980000,6),(12,972.200000,NULL,380.700000,6),(13,972.400000,NULL,433.770000,6),(14,972.600000,NULL,489.110000,6),(15,972.800000,NULL,546.230000,6),(16,973.000000,NULL,606.220000,6),(17,973.200000,NULL,667.850000,6),(18,973.400000,NULL,731.430000,6),(19,973.600000,NULL,796.900000,6),(20,973.800000,NULL,864.230000,6),(21,974.000000,NULL,933.430000,6),(25,942.000000,0.000000,0.000000,2),(26,942.000000,0.100000,0.120000,2),(27,942.000000,0.200000,0.320000,2),(28,942.000000,0.300000,0.550000,2),(29,942.000000,0.400000,0.910000,2),(30,942.000000,0.500000,1.250000,2),(31,942.000000,0.600000,1.710000,2),(32,944.000000,0.000000,0.000000,2),(33,944.000000,0.100000,0.160000,2),(34,944.000000,0.200000,0.420000,2),(35,944.000000,0.300000,0.730000,2),(36,944.000000,0.400000,1.220000,2),(37,944.000000,0.500000,1.670000,2),(38,944.000000,0.600000,2.240000,2),(39,946.000000,0.000000,0.000000,2),(40,946.000000,0.100000,0.190000,2),(41,946.000000,0.200000,0.500000,2),(42,946.000000,0.300000,0.840000,2),(43,946.000000,0.400000,1.460000,2),(44,946.000000,0.500000,2.010000,2),(45,946.000000,0.600000,2.690000,2),(46,948.000000,0.000000,0.000000,2),(47,948.000000,0.100000,0.210000,2),(48,948.000000,0.200000,0.570000,2),(49,948.000000,0.300000,0.990000,2),(50,948.000000,0.400000,1.660000,2),(51,948.000000,0.500000,2.290000,2),(52,948.000000,0.600000,3.090000,2),(53,950.000000,0.000000,0.000000,2),(54,950.000000,0.100000,0.240000,2),(55,950.000000,0.200000,0.630000,2),(56,950.000000,0.300000,1.100000,2),(57,950.000000,0.400000,1.840000,2),(58,950.000000,0.500000,2.540000,2),(59,950.000000,0.600000,3.430000,2),(60,952.000000,0.000000,0.000000,2),(61,952.000000,0.100000,0.260000,2),(62,952.000000,0.200000,0.690000,2),(63,952.000000,0.300000,1.200000,2),(64,952.000000,0.400000,2.010000,2),(65,952.000000,0.500000,2.780000,2),(66,952.000000,0.600000,3.740000,2),(67,954.000000,0.000000,0.000000,2),(68,954.000000,0.100000,0.280000,2),(69,954.000000,0.200000,0.740000,2),(70,954.000000,0.300000,1.290000,2),(71,954.000000,0.400000,2.160000,2),(72,954.000000,0.500000,2.990000,2),(73,954.000000,0.600000,4.030000,2),(74,956.000000,0.000000,0.000000,2),(75,956.000000,0.100000,0.300000,2),(76,956.000000,0.200000,0.790000,2),(77,956.000000,0.300000,1.380000,2),(78,956.000000,0.400000,2.310000,2),(79,956.000000,0.500000,3.190000,2),(80,956.000000,0.600000,4.300000,2),(81,958.000000,0.000000,0.000000,2),(82,958.000000,0.100000,0.310000,2),(83,958.000000,0.200000,0.830000,2),(84,958.000000,0.300000,1.460000,2),(85,958.000000,0.400000,2.440000,2),(86,958.000000,0.500000,3.370000,2),(87,958.000000,0.600000,4.550000,2),(88,960.000000,0.000000,0.000000,2),(89,960.000000,0.100000,0.330000,2),(90,960.000000,0.200000,0.880000,2),(91,960.000000,0.300000,1.540000,2),(92,960.000000,0.400000,2.570000,2),(93,960.000000,0.500000,3.550000,2),(94,960.000000,0.600000,4.790000,2),(95,962.000000,0.000000,0.000000,2),(96,962.000000,0.100000,0.340000,2),(97,962.000000,0.200000,0.920000,2),(98,962.000000,0.300000,1.610000,2),(99,962.000000,0.400000,2.690000,2),(100,962.000000,0.500000,3.720000,2),(101,962.000000,0.600000,5.030000,2),(102,964.000000,0.000000,0.000000,2),(103,964.000000,0.100000,0.360000,2),(104,964.000000,0.200000,0.960000,2),(105,964.000000,0.300000,1.680000,2),(106,964.000000,0.400000,2.810000,2),(107,964.000000,0.500000,3.880000,2),(108,964.000000,0.600000,5.240000,2),(109,966.000000,0.000000,0.000000,2),(110,966.000000,0.100000,0.370000,2),(111,966.000000,0.200000,0.990000,2),(112,966.000000,0.300000,1.740000,2),(113,966.000000,0.400000,2.920000,2),(114,966.000000,0.500000,4.040000,2),(115,966.000000,0.600000,5.450000,2),(116,968.000000,0.000000,0.000000,2),(117,968.000000,0.100000,0.390000,2),(118,968.000000,0.200000,1.030000,2),(119,968.000000,0.300000,1.810000,2),(120,968.000000,0.400000,3.030000,2),(121,968.000000,0.500000,4.190000,2),(122,968.000000,0.600000,5.650000,2),(123,970.000000,0.000000,0.000000,2),(124,970.000000,0.100000,0.400000,2),(125,970.000000,0.200000,1.070000,2),(126,970.000000,0.300000,1.870000,2),(127,970.000000,0.400000,3.130000,2),(128,970.000000,0.500000,4.330000,2),(129,970.000000,0.600000,5.840000,2),(130,972.750000,0.000000,0.000000,2),(131,972.750000,0.100000,0.420000,2),(132,972.750000,0.200000,1.120000,2),(133,972.750000,0.300000,1.950000,2),(134,972.750000,0.400000,3.270000,2),(135,972.750000,0.500000,4.520000,2),(136,972.750000,0.600000,6.100000,2),(137,973.250000,0.000000,0.000000,2),(138,973.250000,0.100000,0.420000,2),(139,973.250000,0.200000,1.120000,2),(140,973.250000,0.300000,1.970000,2),(141,973.250000,0.400000,3.290000,2),(142,973.250000,0.500000,4.550000,2),(143,973.250000,0.600000,6.140000,2),(144,942.000000,0.000000,0.000000,3),(145,942.000000,0.100000,0.120000,3),(146,942.000000,0.200000,0.320000,3),(147,942.000000,0.300000,0.550000,3),(148,942.000000,0.400000,0.910000,3),(149,942.000000,0.500000,1.250000,3),(150,942.000000,0.600000,1.710000,3),(151,944.000000,0.000000,0.000000,3),(152,944.000000,0.100000,0.160000,3),(153,944.000000,0.200000,0.420000,3),(154,944.000000,0.300000,0.730000,3),(155,944.000000,0.400000,1.220000,3),(156,944.000000,0.500000,1.670000,3),(157,944.000000,0.600000,2.240000,3),(158,946.000000,0.000000,0.000000,3),(159,946.000000,0.100000,0.190000,3),(160,946.000000,0.200000,0.500000,3),(161,946.000000,0.300000,0.840000,3),(162,946.000000,0.400000,1.460000,3),(163,946.000000,0.500000,2.010000,3),(164,946.000000,0.600000,2.690000,3),(165,948.000000,0.000000,0.000000,3),(166,948.000000,0.100000,0.210000,3),(167,948.000000,0.200000,0.570000,3),(168,948.000000,0.300000,0.990000,3),(169,948.000000,0.400000,1.660000,3),(170,948.000000,0.500000,2.290000,3),(171,948.000000,0.600000,3.090000,3),(172,950.000000,0.000000,0.000000,3),(173,950.000000,0.100000,0.240000,3),(174,950.000000,0.200000,0.630000,3),(175,950.000000,0.300000,1.100000,3),(176,950.000000,0.400000,1.840000,3),(177,950.000000,0.500000,2.540000,3),(178,950.000000,0.600000,3.430000,3),(179,952.000000,0.000000,0.000000,3),(180,952.000000,0.100000,0.260000,3),(181,952.000000,0.200000,0.690000,3),(182,952.000000,0.300000,1.200000,3),(183,952.000000,0.400000,2.010000,3),(184,952.000000,0.500000,2.780000,3),(185,952.000000,0.600000,3.740000,3),(186,954.000000,0.000000,0.000000,3),(187,954.000000,0.100000,0.280000,3),(188,954.000000,0.200000,0.740000,3),(189,954.000000,0.300000,1.290000,3),(190,954.000000,0.400000,2.160000,3),(191,954.000000,0.500000,2.990000,3),(192,954.000000,0.600000,4.030000,3),(193,956.000000,0.000000,0.000000,3),(194,956.000000,0.100000,0.300000,3),(195,956.000000,0.200000,0.790000,3),(196,956.000000,0.300000,1.380000,3),(197,956.000000,0.400000,2.310000,3),(198,956.000000,0.500000,3.190000,3),(199,956.000000,0.600000,4.300000,3),(200,958.000000,0.000000,0.000000,3),(201,958.000000,0.100000,0.310000,3),(202,958.000000,0.200000,0.830000,3),(203,958.000000,0.300000,1.460000,3),(204,958.000000,0.400000,2.440000,3),(205,958.000000,0.500000,3.370000,3),(206,958.000000,0.600000,4.550000,3),(207,960.000000,0.000000,0.000000,3),(208,960.000000,0.100000,0.330000,3),(209,960.000000,0.200000,0.880000,3),(210,960.000000,0.300000,1.540000,3),(211,960.000000,0.400000,2.570000,3),(212,960.000000,0.500000,3.550000,3),(213,960.000000,0.600000,4.790000,3),(214,962.000000,0.000000,0.000000,3),(215,962.000000,0.100000,0.340000,3),(216,962.000000,0.200000,0.920000,3),(217,962.000000,0.300000,1.610000,3),(218,962.000000,0.400000,2.690000,3),(219,962.000000,0.500000,3.720000,3),(220,962.000000,0.600000,5.030000,3),(221,964.000000,0.000000,0.000000,3),(222,964.000000,0.100000,0.360000,3),(223,964.000000,0.200000,0.960000,3),(224,964.000000,0.300000,1.680000,3),(225,964.000000,0.400000,2.810000,3),(226,964.000000,0.500000,3.880000,3),(227,964.000000,0.600000,5.240000,3),(228,966.000000,0.000000,0.000000,3),(229,966.000000,0.100000,0.370000,3),(230,966.000000,0.200000,0.990000,3),(231,966.000000,0.300000,1.740000,3),(232,966.000000,0.400000,2.920000,3),(233,966.000000,0.500000,4.040000,3),(234,966.000000,0.600000,5.450000,3),(235,968.000000,0.000000,0.000000,3),(236,968.000000,0.100000,0.390000,3),(237,968.000000,0.200000,1.030000,3),(238,968.000000,0.300000,1.810000,3),(239,968.000000,0.400000,3.030000,3),(240,968.000000,0.500000,4.190000,3),(241,968.000000,0.600000,5.650000,3),(242,970.000000,0.000000,0.000000,3),(243,970.000000,0.100000,0.400000,3),(244,970.000000,0.200000,1.070000,3),(245,970.000000,0.300000,1.870000,3),(246,970.000000,0.400000,3.130000,3),(247,970.000000,0.500000,4.330000,3),(248,970.000000,0.600000,5.840000,3),(249,941.000000,0.000000,0.000000,7),(250,941.000000,0.100000,0.087000,7),(251,941.000000,0.200000,0.171000,7),(252,941.000000,0.300000,0.292000,7),(253,941.000000,0.400000,0.342000,7),(254,942.000000,0.000000,0.000000,7),(255,942.000000,0.100000,0.118000,7),(256,942.000000,0.200000,0.229000,7),(257,942.000000,0.300000,0.386000,7),(258,942.000000,0.400000,0.443000,7),(259,943.000000,0.000000,0.000000,7),(260,943.000000,0.100000,0.145000,7),(261,943.000000,0.200000,0.283000,7),(262,943.000000,0.300000,0.479000,7),(263,943.000000,0.400000,0.554000,7),(264,944.000000,0.000000,0.000000,7),(265,944.000000,0.100000,0.168000,7),(266,944.000000,0.200000,0.328000,7),(267,944.000000,0.300000,0.557000,7),(268,944.000000,0.400000,0.645000,7),(269,945.000000,0.000000,0.000000,7),(270,945.000000,0.100000,0.188000,7),(271,945.000000,0.200000,0.368000,7),(272,945.000000,0.300000,0.626000,7),(273,945.000000,0.400000,0.726000,7),(274,946.000000,0.000000,0.000000,7),(275,946.000000,0.100000,0.206000,7),(276,946.000000,0.200000,0.404000,7),(277,946.000000,0.300000,0.687000,7),(278,946.000000,0.400000,0.799000,7),(279,947.000000,0.000000,0.000000,7),(280,947.000000,0.100000,0.223000,7),(281,947.000000,0.200000,0.437000,7),(282,947.000000,0.300000,0.744000,7),(283,947.000000,0.400000,0.866000,7),(284,948.000000,0.000000,0.000000,7),(285,948.000000,0.100000,0.238000,7),(286,948.000000,0.200000,0.467000,7),(287,948.000000,0.300000,0.797000,7),(288,948.000000,0.400000,0.928000,7),(289,949.000000,0.000000,0.000000,7),(290,949.000000,0.100000,0.253000,7),(291,949.000000,0.200000,0.496000,7),(292,949.000000,0.300000,0.846000,7),(293,949.000000,0.400000,0.986000,7),(294,950.000000,0.000000,0.000000,7),(295,950.000000,0.100000,0.266000,7),(296,950.000000,0.200000,0.523000,7),(297,950.000000,0.300000,0.893000,7),(298,950.000000,0.400000,1.040000,7),(299,951.000000,0.000000,0.000000,7),(300,951.000000,0.100000,0.280000,7),(301,951.000000,0.200000,0.549000,7),(302,951.000000,0.300000,0.938000,7),(303,951.000000,0.400000,1.092000,7),(304,952.000000,0.000000,0.000000,7),(305,952.000000,0.100000,0.292000,7),(306,952.000000,0.200000,0.574000,7),(307,952.000000,0.300000,0.980000,7),(308,952.000000,0.400000,1.142000,7),(309,953.000000,0.000000,0.000000,7),(310,953.000000,0.100000,0.304000,7),(311,953.000000,0.200000,0.598000,7),(312,953.000000,0.300000,1.021000,7),(313,953.000000,0.400000,1.190000,7),(314,954.000000,0.000000,0.000000,7),(315,954.000000,0.100000,0.316000,7),(316,954.000000,0.200000,0.620000,7),(317,954.000000,0.300000,1.060000,7),(318,954.000000,0.400000,1.235000,7),(319,955.000000,0.000000,0.000000,7),(320,955.000000,0.100000,0.327000,7),(321,955.000000,0.200000,0.642000,7),(322,955.000000,0.300000,1.097000,7),(323,955.000000,0.400000,1.280000,7),(324,956.000000,0.000000,0.000000,7),(325,956.000000,0.100000,0.337000,7),(326,956.000000,0.200000,0.664000,7),(327,956.000000,0.300000,1.134000,7),(328,956.000000,0.400000,1.322000,7),(329,957.000000,0.000000,0.000000,7),(330,957.000000,0.100000,0.348000,7),(331,957.000000,0.200000,0.684000,7),(332,957.000000,0.300000,1.169000,7),(333,957.000000,0.400000,1.364000,7),(334,958.000000,0.000000,0.000000,7),(335,958.000000,0.100000,0.358000,7),(336,958.000000,0.200000,0.704000,7),(337,958.000000,0.300000,1.203000,7),(338,958.000000,0.400000,1.404000,7),(339,959.000000,0.000000,0.000000,7),(340,959.000000,0.100000,0.368000,7),(341,959.000000,0.200000,0.724000,7),(342,959.000000,0.300000,1.237000,7),(343,959.000000,0.400000,1.443000,7),(344,960.000000,0.000000,0.000000,7),(345,960.000000,0.100000,0.377000,7),(346,960.000000,0.200000,0.743000,7),(347,960.000000,0.300000,1.269000,7),(348,960.000000,0.400000,1.481000,7),(349,962.000000,0.000000,0.000000,7),(350,962.000000,0.100000,0.396000,7),(351,962.000000,0.200000,0.779000,7),(352,962.000000,0.300000,1.332000,7),(353,962.000000,0.400000,1.554000,7),(354,964.000000,0.000000,0.000000,7),(355,964.000000,0.100000,0.414000,7),(356,964.000000,0.200000,0.814000,7),(357,964.000000,0.300000,1.391000,7),(358,964.000000,0.400000,1.624000,7),(359,966.000000,0.000000,0.000000,7),(360,966.000000,0.100000,0.431000,7),(361,966.000000,0.200000,0.847000,7),(362,966.000000,0.300000,1.449000,7),(363,966.000000,0.400000,1.691000,7),(364,968.000000,0.000000,0.000000,7),(365,968.000000,0.100000,0.447000,7),(366,968.000000,0.200000,0.879000,7),(367,968.000000,0.300000,1.504000,7),(368,968.000000,0.400000,1.755000,7),(369,970.000000,0.000000,0.000000,7),(370,970.000000,0.100000,0.463000,7),(371,970.000000,0.200000,0.910000,7),(372,970.000000,0.300000,1.557000,7),(373,970.000000,0.400000,1.817000,7),(374,974.000000,0.000000,0.000000,7),(375,974.000000,0.100000,0.492000,7),(376,974.000000,0.200000,0.969000,7),(377,974.000000,0.300000,1.658000,7),(378,974.000000,0.400000,1.935000,7),(379,976.000000,0.000000,0.000000,7),(380,976.000000,0.100000,0.507000,7),(381,976.000000,0.200000,0.998000,7),(382,976.000000,0.300000,1.706000,7),(383,976.000000,0.400000,1.992000,7),(384,933.000000,NULL,0.000000,5),(385,934.000000,NULL,10000.000000,5),(386,935.000000,NULL,10000.000000,5),(387,936.000000,NULL,20000.000000,5),(388,937.000000,NULL,30000.000000,5),(389,938.000000,NULL,40000.000000,5),(390,939.000000,NULL,50000.000000,5),(391,940.000000,NULL,70000.000000,5),(392,941.000000,NULL,100000.000000,5),(393,942.000000,NULL,130000.000000,5),(394,943.000000,NULL,160000.000000,5),(395,944.000000,NULL,200000.000000,5),(396,945.000000,NULL,250000.000000,5),(397,946.000000,NULL,290000.000000,5),(398,947.000000,NULL,350000.000000,5),(399,948.000000,NULL,400000.000000,5),(400,948.950000,NULL,457000.000000,5),(401,949.000000,NULL,460000.000000,5),(402,950.000000,NULL,530000.000000,5),(403,951.000000,NULL,600000.000000,5),(404,952.000000,NULL,670000.000000,5),(405,953.000000,NULL,750000.000000,5),(406,954.000000,NULL,830000.000000,5),(407,955.000000,NULL,920000.000000,5),(408,956.000000,NULL,1010000.000000,5),(409,957.000000,NULL,1110000.000000,5),(410,958.000000,NULL,1210000.000000,5),(411,959.000000,NULL,1310000.000000,5),(412,960.000000,NULL,1423000.000000,5),(413,961.000000,NULL,1537000.000000,5),(414,962.000000,NULL,1660000.000000,5),(415,963.000000,NULL,1780000.000000,5),(416,964.000000,NULL,1910000.000000,5),(417,965.000000,NULL,2040000.000000,5),(418,966.000000,NULL,2180000.000000,5),(419,967.000000,NULL,2330000.000000,5),(420,968.000000,NULL,2480000.000000,5),(421,969.000000,NULL,2640000.000000,5),(422,970.000000,NULL,2800000.000000,5),(423,971.000000,NULL,2970000.000000,5),(424,972.000000,NULL,3140000.000000,5),(425,973.000000,NULL,3320000.000000,5),(426,974.000000,NULL,3510000.000000,5),(427,975.000000,NULL,3700000.000000,5),(431,0.000000,NULL,0.000000,6),(432,0.000000,0.000000,0.000000,8),(433,0.000000,6.750000,5.570000,8),(434,0.000000,9.400000,5.590000,8);
/*!40000 ALTER TABLE `station_interpolationrow` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_interpolationtable`
--

DROP TABLE IF EXISTS `station_interpolationtable`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_interpolationtable` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `table_type` varchar(20) NOT NULL,
  `version` varchar(100) NOT NULL,
  `name` varchar(200) NOT NULL,
  `description` longtext NOT NULL,
  `valid_from` date NOT NULL,
  `valid_to` date NOT NULL,
  `source_file` varchar(100) DEFAULT NULL,
  `uploaded_at` datetime(6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_table_type_version` (`table_type`,`version`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_interpolationtable`
--

LOCK TABLES `station_interpolationtable` WRITE;
/*!40000 ALTER TABLE `station_interpolationtable` DISABLE KEYS */;
INSERT INTO `station_interpolationtable` VALUES (2,'ZAQ','ver3_XTT_KH gửi MNC-973.25','','','2026-04-17','2036-04-17','interpolation_tables/ZAQ_4.csv','2026-04-17 06:57:41.002000',1,'2026-04-17 06:57:41.009000','2026-04-17 06:57:41.009000'),(3,'ZAQ','ver2_XTT_KH gửi MNC-MNDBT','','','2026-04-17','2036-04-17','interpolation_tables/ZAQ_5.csv','2026-04-17 06:58:06.899000',1,'2026-04-17 06:58:06.915000','2026-04-17 06:58:06.915000'),(5,'ZV','ver1','','','2026-04-17','2036-04-17','interpolation_tables/ZV_3.csv','2026-04-17 06:58:49.368000',1,'2026-04-17 06:58:49.375000','2026-04-17 06:58:49.375000'),(6,'FFZQ','ver1','','','2026-04-17','2036-04-17','interpolation_tables/FFZQ_1.csv','2026-04-17 06:59:07.009000',1,'2026-04-17 06:59:07.017000','2026-04-17 06:59:07.017000'),(7,'ZAQ','ver1_XTT','','','2026-04-17','2036-04-17','interpolation_tables/ZAQ_6.csv','2026-04-17 06:59:46.901000',1,'2026-04-17 06:59:46.912000','2026-04-17 06:59:46.912000'),(8,'HPQ','HQP','','','2026-04-21','2036-04-21','interpolation_tables/HPQ_ver1_2.csv','2026-04-21 09:58:39.427000',1,'2026-04-21 09:58:39.446000','2026-04-21 09:58:39.446000');
/*!40000 ALTER TABLE `station_interpolationtable` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_modbustcpsensorconfig`
--

DROP TABLE IF EXISTS `station_modbustcpsensorconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_modbustcpsensorconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `sensor_name` varchar(100) NOT NULL,
  `slave_id` smallint(5) unsigned NOT NULL CHECK (`slave_id` >= 0),
  `register_address` int(10) unsigned NOT NULL CHECK (`register_address` >= 0),
  `function_code` varchar(5) NOT NULL,
  `data_type` varchar(10) NOT NULL,
  `scale` decimal(18,6) DEFAULT NULL,
  `poll_interval_sec` int(10) unsigned NOT NULL CHECK (`poll_interval_sec` >= 0),
  `host` varchar(255) NOT NULL,
  `port` int(10) unsigned NOT NULL CHECK (`port` >= 0),
  `timeout_ms` int(10) unsigned NOT NULL CHECK (`timeout_ms` >= 0),
  `station_id` bigint(20) NOT NULL,
  `channel_code` varchar(10) NOT NULL,
  `register_order` varchar(3) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_modbustcpsensorc_station_id_channel_code_80bf7072_uniq` (`station_id`,`channel_code`),
  KEY `station_modbustcpsensorconfig_station_id_7bc5fc7d` (`station_id`),
  CONSTRAINT `station_modbustcpsen_station_id_7bc5fc7d_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_modbustcpsensorconfig`
--

LOCK TABLES `station_modbustcpsensorconfig` WRITE;
/*!40000 ALTER TABLE `station_modbustcpsensorconfig` DISABLE KEYS */;
INSERT INTO `station_modbustcpsensorconfig` VALUES (18,'','weight',NULL,NULL,NULL,NULL,NULL,0,'tcp_V1',1,0,'03','float32',NULL,60,'192.168.0.100',502,3000,17,'V1','BE'),(19,'m','weight',0.010000,NULL,NULL,NULL,NULL,1,'P_H1',2,0,'04','int16',NULL,60,'192.168.3.254',5000,3000,18,'V1','LE'),(20,'','weight',0.010000,NULL,NULL,NULL,NULL,1,'Q_H1',2,1,'04','int16',NULL,60,'192.168.3.254',5000,3000,18,'V2','LE'),(21,'','weight',0.010000,NULL,NULL,NULL,NULL,1,'P_H2',2,2,'04','int16',NULL,60,'192.168.3.254',5000,3000,18,'V3','LE'),(22,'MW','weight',0.010000,NULL,NULL,NULL,NULL,1,'Q_H2',2,3,'04','int16',NULL,60,'192.168.3.254',5000,3000,18,'V4','LE');
/*!40000 ALTER TABLE `station_modbustcpsensorconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_operationplan`
--

DROP TABLE IF EXISTS `station_operationplan`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_operationplan` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `scenario_type` varchar(20) NOT NULL,
  `recalc_hours` smallint(5) unsigned NOT NULL CHECK (`recalc_hours` >= 0),
  `inflow_mode` varchar(20) NOT NULL,
  `inflow_manual_m3s` decimal(10,3) DEFAULT NULL,
  `schedule_mode` varchar(20) NOT NULL,
  `apply_from` datetime(6) NOT NULL,
  `status` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `note` longtext NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `station_operationplan_created_by_id_cd0c97d4_fk_auth_user_id` (`created_by_id`),
  KEY `station_operationplan_station_id_b4b015f3_fk_station_station_id` (`station_id`),
  CONSTRAINT `station_operationplan_created_by_id_cd0c97d4_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `station_operationplan_station_id_b4b015f3_fk_station_station_id` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_operationplan`
--

LOCK TABLES `station_operationplan` WRITE;
/*!40000 ALTER TABLE `station_operationplan` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_operationplan` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_operationschedulerow`
--

DROP TABLE IF EXISTS `station_operationschedulerow`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_operationschedulerow` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `order` smallint(5) unsigned NOT NULL CHECK (`order` >= 0),
  `time_start` time(6) NOT NULL,
  `time_end` time(6) NOT NULL,
  `plan_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `station_operationsch_plan_id_1dd0bca6_fk_station_o` (`plan_id`),
  CONSTRAINT `station_operationsch_plan_id_1dd0bca6_fk_station_o` FOREIGN KEY (`plan_id`) REFERENCES `station_operationplan` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_operationschedulerow`
--

LOCK TABLES `station_operationschedulerow` WRITE;
/*!40000 ALTER TABLE `station_operationschedulerow` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_operationschedulerow` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_precipforecast`
--

DROP TABLE IF EXISTS `station_precipforecast`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_precipforecast` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `forecast_date` date NOT NULL,
  `fetched_at` datetime(6) NOT NULL,
  `data` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`data`)),
  `zone_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_precipforecast_zone_id_forecast_date_8efe1448_uniq` (`zone_id`,`forecast_date`),
  CONSTRAINT `station_precipforeca_zone_id_751d9c37_fk_station_w` FOREIGN KEY (`zone_id`) REFERENCES `station_watershedzone` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_precipforecast`
--

LOCK TABLES `station_precipforecast` WRITE;
/*!40000 ALTER TABLE `station_precipforecast` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_precipforecast` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_profile`
--

DROP TABLE IF EXISTS `station_profile`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_profile` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `role` varchar(20) NOT NULL,
  `display_name` varchar(100) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `organization` varchar(200) NOT NULL,
  `timezone` varchar(50) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `user_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `station_profile_user_id_313932c5_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_profile`
--

LOCK TABLES `station_profile` WRITE;
/*!40000 ALTER TABLE `station_profile` DISABLE KEYS */;
INSERT INTO `station_profile` VALUES (1,'viewer','thước','098258333','nhân viên','Asia/Ho_Chi_Minh','2026-03-29 18:19:03.040000','2026-03-29 18:19:17.531000',1),(2,'viewer','','','','Asia/Ho_Chi_Minh','2026-03-29 18:42:55.603000','2026-03-29 18:42:55.603000',2),(3,'engineer','Test FE User','','','Asia/Ho_Chi_Minh','2026-07-04 21:36:32.370145','2026-07-04 21:36:32.370183',3),(4,'viewer','','','','Asia/Ho_Chi_Minh','2026-07-05 04:53:20.472202','2026-07-05 04:53:20.476240',4);
/*!40000 ALTER TABLE `station_profile` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_rs485bus1sensorconfig`
--

DROP TABLE IF EXISTS `station_rs485bus1sensorconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_rs485bus1sensorconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `sensor_name` varchar(100) NOT NULL,
  `slave_id` smallint(5) unsigned NOT NULL CHECK (`slave_id` >= 0),
  `register_address` int(10) unsigned NOT NULL CHECK (`register_address` >= 0),
  `function_code` varchar(5) NOT NULL,
  `data_type` varchar(10) NOT NULL,
  `scale` decimal(18,6) DEFAULT NULL,
  `poll_interval_sec` int(10) unsigned NOT NULL CHECK (`poll_interval_sec` >= 0),
  `station_id` bigint(20) NOT NULL,
  `channel_code` varchar(10) NOT NULL,
  `register_order` varchar(3) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_rs485bus1sensorc_station_id_channel_code_4212ce46_uniq` (`station_id`,`channel_code`),
  KEY `station_rs485bus1sensorconfig_station_id_3737ae47` (`station_id`),
  CONSTRAINT `station_rs485bus1sen_station_id_3737ae47_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_rs485bus1sensorconfig`
--

LOCK TABLES `station_rs485bus1sensorconfig` WRITE;
/*!40000 ALTER TABLE `station_rs485bus1sensorconfig` DISABLE KEYS */;
INSERT INTO `station_rs485bus1sensorconfig` VALUES (11,'','weight',1.000000,NULL,NULL,NULL,NULL,0,'rs485_1_V1',1,0,'03','int16',NULL,60,17,'V1','BE'),(12,'','weight',NULL,NULL,NULL,NULL,NULL,0,'rs485_1_V1',1,1,'03','int16',NULL,60,18,'V1','LE');
/*!40000 ALTER TABLE `station_rs485bus1sensorconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_rs485bus2sensorconfig`
--

DROP TABLE IF EXISTS `station_rs485bus2sensorconfig`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_rs485bus2sensorconfig` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `unit` varchar(30) NOT NULL,
  `calc_mode` varchar(30) NOT NULL,
  `weight` decimal(18,6) DEFAULT NULL,
  `x1` decimal(18,6) DEFAULT NULL,
  `y1` decimal(18,6) DEFAULT NULL,
  `x2` decimal(18,6) DEFAULT NULL,
  `y2` decimal(18,6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `sensor_name` varchar(100) NOT NULL,
  `slave_id` smallint(5) unsigned NOT NULL CHECK (`slave_id` >= 0),
  `register_address` int(10) unsigned NOT NULL CHECK (`register_address` >= 0),
  `function_code` varchar(5) NOT NULL,
  `data_type` varchar(10) NOT NULL,
  `scale` decimal(18,6) DEFAULT NULL,
  `poll_interval_sec` int(10) unsigned NOT NULL CHECK (`poll_interval_sec` >= 0),
  `station_id` bigint(20) NOT NULL,
  `channel_code` varchar(10) NOT NULL,
  `register_order` varchar(3) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_rs485bus2sensorc_station_id_channel_code_16683fe0_uniq` (`station_id`,`channel_code`),
  KEY `station_rs485bus2sensorconfig_station_id_41d18987` (`station_id`),
  CONSTRAINT `station_rs485bus2sen_station_id_41d18987_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_rs485bus2sensorconfig`
--

LOCK TABLES `station_rs485bus2sensorconfig` WRITE;
/*!40000 ALTER TABLE `station_rs485bus2sensorconfig` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_rs485bus2sensorconfig` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_schedulerowunit`
--

DROP TABLE IF EXISTS `station_schedulerowunit`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_schedulerowunit` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `p_mw` decimal(7,2) DEFAULT NULL,
  `row_id` bigint(20) NOT NULL,
  `turbine_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_schedulerowunit_row_id_turbine_id_2a5e4491_uniq` (`row_id`,`turbine_id`),
  KEY `station_schedulerowu_turbine_id_7a658450_fk_station_c` (`turbine_id`),
  CONSTRAINT `station_schedulerowu_row_id_51114f33_fk_station_o` FOREIGN KEY (`row_id`) REFERENCES `station_operationschedulerow` (`id`),
  CONSTRAINT `station_schedulerowu_turbine_id_7a658450_fk_station_c` FOREIGN KEY (`turbine_id`) REFERENCES `station_calculatedvalue` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_schedulerowunit`
--

LOCK TABLES `station_schedulerowunit` WRITE;
/*!40000 ALTER TABLE `station_schedulerowunit` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_schedulerowunit` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_siteprofile`
--

DROP TABLE IF EXISTS `station_siteprofile`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_siteprofile` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `delta_t_seconds` int(11) NOT NULL,
  `moving_avg_points` int(11) NOT NULL,
  `negative_flow_handling` varchar(20) NOT NULL,
  `default_station_id` bigint(20) DEFAULT NULL,
  `site_id` int(11) NOT NULL,
  `calc_interval_minutes` int(11) NOT NULL,
  `auto_reset_interval_minutes` int(11) NOT NULL,
  `curve_number` decimal(5,2) DEFAULT NULL,
  `dfwl` decimal(8,3) DEFAULT NULL,
  `dwl` decimal(8,3) DEFAULT NULL,
  `nwl` decimal(8,3) DEFAULT NULL,
  `p_overload` decimal(7,2) DEFAULT NULL,
  `p_rated` decimal(7,2) DEFAULT NULL,
  `q_max_total` decimal(8,3) DEFAULT NULL,
  `q_spill_design` decimal(8,3) DEFAULT NULL,
  `turbine_count` smallint(5) unsigned NOT NULL CHECK (`turbine_count` >= 0),
  `turbine_eta` decimal(5,4) NOT NULL,
  `watershed_area_km2` decimal(10,3) DEFAULT NULL,
  `z_dam_crest` decimal(8,3) DEFAULT NULL,
  `z_tailwater` decimal(8,3) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `site_id` (`site_id`),
  KEY `station_siteprofile_default_station_id_0a79465d_fk_station_s` (`default_station_id`),
  CONSTRAINT `station_siteprofile_default_station_id_0a79465d_fk_station_s` FOREIGN KEY (`default_station_id`) REFERENCES `station_station` (`id`),
  CONSTRAINT `station_siteprofile_site_id_bfee9670_fk_django_site_id` FOREIGN KEY (`site_id`) REFERENCES `django_site` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_siteprofile`
--

LOCK TABLES `station_siteprofile` WRITE;
/*!40000 ALTER TABLE `station_siteprofile` DISABLE KEYS */;
INSERT INTO `station_siteprofile` VALUES (1,900,5,'approximate',NULL,1,1,60,75.00,974.000,942.000,970.000,13.50,12.00,12.000,0.502,2,0.9000,84.450,977.000,805.759);
/*!40000 ALTER TABLE `station_siteprofile` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_siteprofile_auto_reset_stations`
--

DROP TABLE IF EXISTS `station_siteprofile_auto_reset_stations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_siteprofile_auto_reset_stations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `siteprofile_id` bigint(20) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_siteprofile_auto_siteprofile_id_station_i_4c37ae42_uniq` (`siteprofile_id`,`station_id`),
  KEY `station_siteprofile__station_id_56df1cec_fk_station_s` (`station_id`),
  CONSTRAINT `station_siteprofile__siteprofile_id_f37c7006_fk_station_s` FOREIGN KEY (`siteprofile_id`) REFERENCES `station_siteprofile` (`id`),
  CONSTRAINT `station_siteprofile__station_id_56df1cec_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_siteprofile_auto_reset_stations`
--

LOCK TABLES `station_siteprofile_auto_reset_stations` WRITE;
/*!40000 ALTER TABLE `station_siteprofile_auto_reset_stations` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_siteprofile_auto_reset_stations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_siteprofile_rainfall_stations`
--

DROP TABLE IF EXISTS `station_siteprofile_rainfall_stations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_siteprofile_rainfall_stations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `siteprofile_id` bigint(20) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_siteprofile_rain_siteprofile_id_station_i_e9d2260a_uniq` (`siteprofile_id`,`station_id`),
  KEY `station_siteprofile__station_id_db0af507_fk_station_s` (`station_id`),
  CONSTRAINT `station_siteprofile__siteprofile_id_7554b1cb_fk_station_s` FOREIGN KEY (`siteprofile_id`) REFERENCES `station_siteprofile` (`id`),
  CONSTRAINT `station_siteprofile__station_id_db0af507_fk_station_s` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_siteprofile_rainfall_stations`
--

LOCK TABLES `station_siteprofile_rainfall_stations` WRITE;
/*!40000 ALTER TABLE `station_siteprofile_rainfall_stations` DISABLE KEYS */;
/*!40000 ALTER TABLE `station_siteprofile_rainfall_stations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_station`
--

DROP TABLE IF EXISTS `station_station`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_station` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `device_id` varchar(10) NOT NULL,
  `province_code` varchar(20) NOT NULL,
  `plant_code` varchar(100) NOT NULL,
  `name` varchar(255) NOT NULL,
  `longitude` decimal(10,6) DEFAULT NULL,
  `latitude` decimal(10,6) DEFAULT NULL,
  `station_status` varchar(20) NOT NULL,
  `last_seen_at` datetime(6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `debug_mode` tinyint(1) NOT NULL,
  `mqtt_password` varchar(64) NOT NULL,
  `device_firmware_version` varchar(32) NOT NULL,
  `device_mqtt_host` varchar(128) NOT NULL,
  `device_mqtt_port` int(10) unsigned DEFAULT NULL CHECK (`device_mqtt_port` >= 0),
  `device_wifi_ssid` varchar(64) NOT NULL,
  `device_wifi_password` varchar(128) NOT NULL,
  `firmware_checksum` varchar(64) NOT NULL,
  `firmware_file` varchar(100) DEFAULT NULL,
  `firmware_uploaded_at` datetime(6) DEFAULT NULL,
  `ota_message` varchar(255) NOT NULL,
  `ota_progress` smallint(5) unsigned NOT NULL CHECK (`ota_progress` >= 0),
  `ota_status` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `device_id` (`device_id`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_station`
--

LOCK TABLES `station_station` WRITE;
/*!40000 ALTER TABLE `station_station` DISABLE KEYS */;
INSERT INTO `station_station` VALUES (17,'FM6A91F8KG','LCA','NXL3','THUONGLUU',104.152952,21.942978,'online','2026-07-05 05:58:11.446326',1,'2026-05-10 02:19:11.343000','2026-05-10 02:19:11.343000',0,'Om%!pB%UccnVcY1%','1.2.6','mqtt.potecovietnam.com',1883,'','','0606fa7eceadd0a13902b328044414b58a4f7194a0224456040a7a903c969ae9','','2026-05-01 15:22:14.086000','✓ Cập nhật thành công! FW: 1.2.4',100,'done'),(18,'C5ZSY4GA0P','LCA','NXL3','NHAMAY',104.137150,21.952697,'online','2026-07-05 05:58:16.588639',1,'2026-05-10 02:19:11.360000','2026-05-10 02:19:11.360000',0,'LKSexb5oLT@$dO31','1.2.3','mqtt.potecovietnam.com',1883,'','','b0de107739aa4305454bcf6da19fdc43567682fe0b541592ee0f4b3b71cab683','','2026-05-01 01:33:09.998000','✓ Cập nhật thành công! FW: 1.2.3',100,'done'),(19,'IHMLFWTN3Q','LCA','NXL3','DOMUA01',NULL,NULL,'online','2026-05-08 08:29:15.959000',1,'2026-05-10 02:19:11.362000','2026-05-10 02:19:11.362000',0,'tC8UVE9q3ThCkL12','1.1.1','mqtt.potecovietnam.com',1883,'','','','',NULL,'',0,''),(22,'0128HNI391','HN','RBAC-TEST','x',NULL,NULL,'offline',NULL,1,'2026-07-05 04:52:58.231010','2026-07-05 04:52:58.231035',0,'zRpfj6c7YF$fP3p3','','',NULL,'','','','',NULL,'',0,'');
/*!40000 ALTER TABLE `station_station` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_stationsensor`
--

DROP TABLE IF EXISTS `station_stationsensor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_stationsensor` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `channel_type` varchar(10) NOT NULL,
  `channel_code` varchar(50) NOT NULL,
  `sensor_code` varchar(50) NOT NULL,
  `name` varchar(200) NOT NULL,
  `unit` varchar(50) NOT NULL,
  `station_id` bigint(20) NOT NULL,
  `last_raw_value` decimal(20,6) DEFAULT NULL,
  `last_real_value` decimal(20,6) DEFAULT NULL,
  `last_measured_at` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_stationsensor_station_id_channel_type__139a23d8_uniq` (`station_id`,`channel_type`,`channel_code`),
  CONSTRAINT `station_stationsensor_station_id_77839619_fk_station_station_id` FOREIGN KEY (`station_id`) REFERENCES `station_station` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_stationsensor`
--

LOCK TABLES `station_stationsensor` WRITE;
/*!40000 ALTER TABLE `station_stationsensor` DISABLE KEYS */;
INSERT INTO `station_stationsensor` VALUES (40,'analog','A5','A5','Z_Thuongluu','m',17,2183.000000,952.697300,'2026-07-05 05:58:11.000000'),(41,'analog','A5','A5','Z_Haluu','m',18,2106.000000,806.570100,'2026-07-05 05:58:16.000000'),(42,'encoder','E1','E1','H_Cuaxa','m',17,0.000000,0.138000,'2026-07-05 05:58:11.000000'),(43,'di','DI1','DI1','Domua02','mm',17,0.000000,0.000000,'2026-07-05 05:58:11.000000'),(44,'di','DI1','DI1','Domua01','mm',19,NULL,NULL,NULL),(45,'tcp','V1','V1','P_H1','m',18,0.000000,0.000000,'2026-07-05 05:58:16.000000'),(46,'tcp','V2','V2','Q_H1','',18,0.000000,0.000000,'2026-07-05 05:58:16.000000'),(47,'tcp','V3','V3','P_H2','',18,0.000000,0.000000,'2026-07-05 05:58:16.000000'),(48,'tcp','V4','V4','Q_H2','MW',18,0.000000,0.000000,'2026-07-05 05:58:16.000000');
/*!40000 ALTER TABLE `station_stationsensor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_watershedzone`
--

DROP TABLE IF EXISTS `station_watershedzone`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_watershedzone` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `color` varchar(20) NOT NULL,
  `coordinates` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`coordinates`)),
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `forecast_lat` decimal(18,14) DEFAULT NULL,
  `forecast_lon` decimal(18,14) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_watershedzone`
--

LOCK TABLES `station_watershedzone` WRITE;
/*!40000 ALTER TABLE `station_watershedzone` DISABLE KEYS */;
INSERT INTO `station_watershedzone` VALUES (5,'Lưu vực 1','#ef4444','[[104.10078894140725, 22.020451807881287], [104.30540930273509, 22.04591170987173], [104.35347448828253, 21.958055715563873], [104.37132727148537, 21.820432944333646], [104.21065222265764, 21.780905611477138], [104.08430944921935, 21.81150837107907], [103.96895300390798, 21.881615015779957], [103.98543249609463, 21.98989388500671], [103.98543249609463, 21.98989388500671], [104.10078894140725, 22.020451807881287]]','2026-04-09 14:06:31.438000','2026-04-09 14:06:44.758000',21.94649500000000,104.13043300000000);
/*!40000 ALTER TABLE `station_watershedzone` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `station_weatherforecast`
--

DROP TABLE IF EXISTS `station_weatherforecast`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `station_weatherforecast` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `forecast_date` date NOT NULL,
  `fetched_at` datetime(6) NOT NULL,
  `hourly_data` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`hourly_data`)),
  `zone_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `station_weatherforecast_zone_id_forecast_date_01193be1_uniq` (`zone_id`,`forecast_date`),
  CONSTRAINT `station_weatherforec_zone_id_62f7dd88_fk_station_w` FOREIGN KEY (`zone_id`) REFERENCES `station_watershedzone` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `station_weatherforecast`
--

LOCK TABLES `station_weatherforecast` WRITE;
/*!40000 ALTER TABLE `station_weatherforecast` DISABLE KEYS */;
INSERT INTO `station_weatherforecast` VALUES (1,'2026-05-25','2026-05-25 09:50:55.880146','{\"models\": [\"NEMSGLOBAL\", \"NEMSGLOBAL_E\", \"AS01\", \"IFS025\", \"ICON\", \"GFS05\", \"MFGLOBAL\", \"UMGLOBAL10\", \"GEM15\", \"AIFS025\", \"IFSHRES\"], \"time\": [\"2026-05-25 00:00\", \"2026-05-25 01:00\", \"2026-05-25 02:00\", \"2026-05-25 03:00\", \"2026-05-25 04:00\", \"2026-05-25 05:00\", \"2026-05-25 06:00\", \"2026-05-25 07:00\", \"2026-05-25 08:00\", \"2026-05-25 09:00\", \"2026-05-25 10:00\", \"2026-05-25 11:00\", \"2026-05-25 12:00\", \"2026-05-25 13:00\", \"2026-05-25 14:00\", \"2026-05-25 15:00\", \"2026-05-25 16:00\", \"2026-05-25 17:00\", \"2026-05-25 18:00\", \"2026-05-25 19:00\", \"2026-05-25 20:00\", \"2026-05-25 21:00\", \"2026-05-25 22:00\", \"2026-05-25 23:00\"], \"precipitation\": [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.4, 0.4, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.6, 0.0, 0.0, 0.2, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.3, 0.0, 0.0, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.01, 0.03, 0.07, 0.11, 0.17, 0.26, 0.36, 0.43, 0.46, 0.47, 0.43, 0.34, 0.22, 0.13, 0.11, 0.13, 0.13, 0.1, 0.06, 0.03, 0.04, 0.05, 0.07, 0.07], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.07, 0.1, 0.12, 0.12, 0.13, 0.15, 0.16, 0.17, 0.17, 0.17, 0.17, 0.16, 0.16, 0.17, 0.2, 0.24, 0.27, 0.26, 0.24, 0.2, 0.13, 0.05, 0.0, 0.02], [0.0, 0.0, 0.08, 0.18, 0.23, 0.19, 0.1, 0.03, 0.02, 0.02, 0.03, 0.04, 0.04, 0.07, 0.1, 0.15, 0.23, 0.41, 0.62, 0.7, 0.53, 0.22, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.02, 0.0, 0.02, 0.07, 0.1, 0.09, 0.06, 0.03, 0.02, 0.01, 0.03, 0.1, 0.19, 0.27, 0.34, 0.41, 0.43, 0.38, 0.29, 0.2, 0.12, 0.05, 0.0, 0.0], [0.05, 0.03, 0.03, 0.03, 0.03, 0.04, 0.06, 0.07, 0.07, 0.06, 0.07, 0.09, 0.11, 0.13, 0.14, 0.14, 0.13, 0.12, 0.11, 0.1, 0.09, 0.08, 0.07, 0.06], [0.12, 0.17, 0.21, 0.24, 0.27, 0.27, 0.27, 0.27, 0.25, 0.24, 0.27, 0.37, 0.51, 0.63, 0.74, 0.83, 0.83, 0.67, 0.4, 0.2, 0.11, 0.08, 0.07, 0.08]], \"temperature\": [[22.49, 22.53, 22.42, 22.38, 22.59, 22.49, 22.82, 24.92, 25.56, 26.94, 28.55, 29.71, 28.48, 29.65, 27.88, 27.78, 28.98, 28.87, 27.97, 27.05, 26.01, 25.07, 24.23, 23.63], [22.18, 22.04, 21.89, 21.73, 21.58, 22.0, 22.59, 23.64, 24.71, 25.47, 26.24, 26.11, 26.15, 26.3, 26.11, 26.14, 25.99, 25.77, 25.27, 24.27, 23.4, 22.78, 22.02, 21.34], [19.57, 18.72, 18.85, 18.9, 18.85, 18.9, 18.91, 18.88, 19.87, 21.11, 21.88, 22.66, 23.83, 24.26, 24.08, 23.44, 23.39, 23.72, 22.97, 21.65, 21.39, 20.93, 20.22, 19.89], [19.54, 19.45, 19.31, 19.15, 19.04, 18.99, 18.99, 19.15, 19.5, 20.01, 20.67, 21.6, 22.68, 23.52, 24.07, 24.38, 24.24, 23.33, 21.96, 20.86, 20.33, 20.07, 19.86, 19.63], [22.87, 22.68, 22.52, 22.37, 22.27, 22.16, 22.1, 22.27, 22.82, 23.61, 24.37, 25.05, 25.71, 26.19, 26.49, 26.62, 26.46, 25.81, 24.88, 24.14, 23.82, 23.7, 23.59, 23.46], [20.22, 19.98, 19.67, 19.34, 19.22, 19.35, 19.69, 20.32, 21.41, 22.78, 24.02, 25.07, 25.99, 26.52, 26.56, 26.21, 25.46, 23.99, 22.11, 20.8, 20.6, 20.95, 21.21, 21.12], [20.55, 20.53, 20.51, 20.5, 20.51, 20.52, 20.54, 20.68, 20.98, 21.39, 21.86, 22.45, 23.09, 23.52, 23.64, 23.56, 23.33, 22.92, 22.36, 21.85, 21.42, 21.03, 20.74, 20.6], [22.72, 22.32, 21.89, 21.45, 21.16, 21.06, 21.12, 21.39, 21.96, 22.73, 23.53, 24.36, 25.21, 25.82, 26.13, 26.2, 25.93, 25.11, 23.96, 23.0, 22.47, 22.14, 21.88, 21.69], [21.23, 21.17, 21.05, 20.88, 20.74, 20.6, 20.48, 20.51, 20.79, 21.21, 21.61, 21.94, 22.24, 22.43, 22.49, 22.45, 22.3, 21.96, 21.51, 21.18, 21.06, 21.06, 21.08, 21.11], [21.3, 21.13, 21.01, 20.92, 20.9, 20.93, 21.04, 21.34, 21.94, 22.74, 23.5, 24.25, 24.97, 25.4, 25.39, 25.08, 24.7, 24.26, 23.73, 23.26, 22.89, 22.57, 22.29, 22.03], [19.99, 19.88, 19.7, 19.51, 19.41, 19.41, 19.52, 19.86, 20.59, 21.56, 22.43, 23.12, 23.71, 24.14, 24.45, 24.6, 24.44, 23.72, 22.69, 21.87, 21.52, 21.4, 21.26, 21.04]], \"windspeed\": [[1.99, 1.99, 1.9, 1.87, 1.99, 1.9, 1.9, 2.33, 2.64, 3.04, 2.9, 3.19, 3.34, 3.12, 2.91, 2.66, 2.51, 2.28, 1.62, 1.5, 1.56, 1.84, 1.99, 2.09], [2.38, 2.15, 2.25, 2.12, 2.21, 2.02, 2.09, 2.12, 2.2, 1.63, 1.86, 2.0, 1.98, 1.7, 1.75, 1.61, 1.49, 1.86, 1.84, 1.61, 1.75, 1.8, 1.84, 1.94], [10.54, 11.13, 10.95, 10.86, 10.72, 10.9, 10.68, 10.46, 7.96, 9.08, 9.32, 10.04, 11.33, 11.61, 11.77, 11.44, 11.84, 11.91, 11.67, 11.17, 11.03, 11.46, 11.82, 11.75], [5.46, 5.63, 5.43, 5.05, 4.74, 4.64, 4.61, 4.59, 4.5, 4.41, 4.4, 4.55, 4.78, 4.9, 4.83, 4.64, 4.43, 4.12, 3.79, 3.64, 3.77, 4.05, 4.31, 4.47], [5.43, 5.46, 5.41, 5.3, 5.16, 4.95, 4.71, 4.56, 4.57, 4.69, 4.84, 5.0, 5.16, 5.24, 5.16, 5.01, 4.86, 4.7, 4.53, 4.46, 4.53, 4.68, 4.82, 4.9], [2.25, 2.28, 2.24, 2.17, 2.13, 2.13, 2.17, 2.28, 2.49, 2.76, 2.94, 2.99, 2.96, 2.92, 2.9, 2.87, 2.72, 2.35, 1.91, 1.66, 1.55, 1.5, 1.53, 1.65], [1.4, 1.48, 1.57, 1.67, 1.71, 1.63, 1.49, 1.39, 1.41, 1.49, 1.52, 1.48, 1.41, 1.36, 1.35, 1.35, 1.33, 1.28, 1.2, 1.12, 0.98, 0.82, 0.72, 0.73], [4.3, 4.67, 4.76, 4.72, 4.67, 4.61, 4.54, 4.61, 4.96, 5.44, 5.74, 5.66, 5.4, 5.28, 5.61, 6.08, 6.13, 5.35, 4.24, 3.55, 3.44, 3.54, 3.58, 3.45], [1.87, 1.92, 2.02, 2.14, 2.19, 2.14, 2.03, 1.92, 1.84, 1.77, 1.71, 1.65, 1.61, 1.58, 1.51, 1.45, 1.43, 1.5, 1.63, 1.72, 1.72, 1.69, 1.66, 1.69], [3.76, 3.86, 3.85, 3.79, 3.73, 3.74, 3.77, 3.73, 3.56, 3.32, 3.2, 3.32, 3.57, 3.7, 3.61, 3.42, 3.23, 3.07, 2.91, 2.82, 2.8, 2.84, 2.91, 3.01], [2.46, 2.72, 2.77, 2.72, 2.69, 2.72, 2.76, 2.83, 2.96, 3.13, 3.27, 3.35, 3.4, 3.42, 3.46, 3.45, 3.23, 2.56, 1.73, 1.3, 1.41, 1.74, 1.98, 1.98]], \"cloudcover\": [[100, 100, 100, 100, 100, 100, 100, 100, 96, 94, 76, 56, 10, 88, 83, 100, 100, 100, 100, 100, 100, 90, 66, 41], [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 87, 50, 11], [94, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 38, 60, 15, 15, 0, 0, 0, 0, 54, 90], [64, 65, 57, 45, 37, 42, 49, 52, 45, 48, 58, 51, 37, 26, 22, 21, 20, 16, 17, 26, 30, 33, 36, 37], [72, 73, 71, 70, 70, 73, 78, 80, 76, 69, 63, 58, 54, 50, 46, 40, 37, 35, 34, 35, 36, 39, 44, 51], [66, 57, 61, 72, 82, 87, 91, 94, 94, 93, 90, 83, 75, 69, 66, 66, 61, 43, 21, 13, 34, 68, 87, 70], [51, 69, 74, 75, 77, 83, 91, 97, 99, 100, 98, 91, 81, 74, 71, 70, 66, 52, 36, 25, 24, 28, 36, 45], [19, 26, 30, 33, 35, 32, 28, 28, 34, 44, 54, 62, 69, 71, 61, 46, 32, 21, 11, 6, 5, 8, 11, 9], [62, 76, 82, 84, 86, 87, 88, 88, 85, 82, 80, 82, 85, 86, 78, 68, 62, 65, 72, 76, 71, 63, 56, 49], [48, 49, 48, 47, 47, 47, 48, 49, 47, 43, 41, 39, 37, 35, 31, 27, 24, 20, 20, 22, 23, 24, 26, 27], [51, 55, 66, 82, 94, 98, 98, 93, 78, 66, 56, 46, 37, 31, 29, 31, 30, 22, 26, 35, 43, 52, 62, 73]], \"relativehumidity\": [[89, 89, 89, 89, 88, 88, 87, 71, 70, 65, 60, 56, 60, 58, 61, 62, 57, 57, 61, 64, 68, 71, 75, 77], [97, 97, 97, 97, 97, 94, 91, 88, 86, 78, 72, 73, 73, 73, 74, 74, 75, 76, 80, 83, 87, 89, 92, 94], [96, 100, 99, 99, 99, 99, 99, 99, 95, 93, 93, 91, 86, 80, 80, 85, 87, 84, 84, 88, 89, 92, 96, 98], [92, 92, 93, 93, 94, 95, 96, 96, 94, 92, 88, 83, 77, 72, 70, 69, 70, 75, 82, 88, 91, 92, 93, 94], [71, 71, 71, 72, 73, 73, 75, 75, 73, 71, 68, 65, 63, 61, 60, 59, 60, 62, 65, 68, 69, 69, 69, 70], [93, 94, 94, 94, 95, 95, 95, 94, 89, 82, 76, 70, 66, 64, 64, 67, 72, 78, 85, 90, 90, 88, 87, 87], [93, 94, 94, 95, 96, 96, 95, 95, 93, 92, 91, 89, 87, 87, 87, 87, 89, 90, 92, 94, 95, 95, 96, 95], [74, 77, 80, 84, 87, 88, 90, 90, 88, 86, 83, 78, 72, 69, 67, 67, 68, 70, 73, 77, 79, 81, 83, 83], [86, 87, 87, 87, 87, 87, 87, 87, 86, 85, 85, 84, 84, 85, 85, 85, 86, 86, 87, 88, 87, 86, 86, 85], [85, 85, 86, 86, 86, 86, 86, 85, 83, 80, 77, 74, 72, 71, 71, 73, 74, 76, 79, 81, 82, 83, 84, 85], [97, 98, 98, 99, 99, 100, 100, 99, 95, 89, 84, 81, 78, 77, 77, 78, 80, 83, 88, 92, 92, 90, 89, 90]], \"precipitation_avg\": [0.025, 0.03, 0.048, 0.068, 0.085, 0.091, 0.092, 0.091, 0.09, 0.143, 0.091, 0.1, 0.194, 0.182, 0.166, 0.2, 0.184, 0.176, 0.156, 0.13, 0.093, 0.048, 0.019, 0.021]}',5),(2,'2026-05-26','2026-05-25 09:50:55.899274','{\"models\": [\"NEMSGLOBAL\", \"NEMSGLOBAL_E\", \"AS01\", \"IFS025\", \"ICON\", \"GFS05\", \"MFGLOBAL\", \"UMGLOBAL10\", \"GEM15\", \"AIFS025\", \"IFSHRES\"], \"time\": [\"2026-05-26 00:00\", \"2026-05-26 01:00\", \"2026-05-26 02:00\", \"2026-05-26 03:00\", \"2026-05-26 04:00\", \"2026-05-26 05:00\", \"2026-05-26 06:00\", \"2026-05-26 07:00\", \"2026-05-26 08:00\", \"2026-05-26 09:00\", \"2026-05-26 10:00\", \"2026-05-26 11:00\", \"2026-05-26 12:00\", \"2026-05-26 13:00\", \"2026-05-26 14:00\", \"2026-05-26 15:00\", \"2026-05-26 16:00\", \"2026-05-26 17:00\", \"2026-05-26 18:00\", \"2026-05-26 19:00\", \"2026-05-26 20:00\", \"2026-05-26 21:00\", \"2026-05-26 22:00\", \"2026-05-26 23:00\"], \"precipitation\": [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.6, 0.0, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.07, 0.07, 0.05, 0.02, 0.0, 0.0, 0.02, 0.03, 0.04, 0.04, 0.03, 0.02, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.07, 0.1, 0.1, 0.09, 0.07, 0.04, 0.02, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.02, 0.05, 0.1, 0.19, 0.29, 0.33, 0.25, 0.1, 0.0, 0.0, 0.03, 0.07, 0.1, 0.15, 0.17, 0.15, 0.1, 0.07, 0.03, 0.0, 0.0, 0.05], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.02, 0.03, 0.03, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.04, 0.03, 0.02, 0.01, 0.0, 0.01, 0.02, 0.03, 0.04, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.04, 0.03, 0.02, 0.01, 0.0, 0.0], [0.12, 0.13, 0.1, 0.04, 0.0, 0.0, 0.0, 0.03, 0.12, 0.23, 0.3, 0.3, 0.27, 0.23, 0.22, 0.22, 0.2, 0.15, 0.08, 0.03, 0.0, 0.0, 0.0, 0.17]], \"temperature\": [[23.16, 22.91, 22.5, 22.3, 21.91, 21.61, 22.23, 25.58, 26.61, 27.76, 29.07, 30.2, 31.26, 31.98, 30.43, 30.12, 31.55, 30.7, 28.99, 27.99, 27.42, 26.57, 25.78, 25.07], [20.74, 20.21, 19.82, 19.56, 19.39, 19.3, 20.18, 23.78, 25.3, 26.72, 27.9, 28.9, 29.68, 30.3, 30.65, 30.77, 30.54, 29.98, 28.71, 27.31, 26.29, 25.49, 24.81, 24.39], [19.69, 19.51, 19.5, 19.55, 19.53, 19.51, 19.56, 19.69, 20.06, 20.67, 21.45, 23.53, 24.39, 25.31, 25.0, 25.21, 25.95, 25.8, 24.72, 23.3, 22.44, 21.54, 20.64, 20.44], [19.45, 19.28, 19.06, 18.85, 18.82, 18.96, 19.29, 19.97, 21.28, 22.95, 24.36, 25.33, 26.04, 26.47, 26.66, 26.57, 25.98, 24.51, 22.54, 21.02, 20.38, 20.18, 20.04, 19.86], [23.34, 23.2, 22.98, 22.73, 22.57, 22.48, 22.48, 22.78, 23.55, 24.63, 25.69, 26.75, 27.79, 28.5, 28.76, 28.69, 28.3, 27.43, 26.24, 25.27, 24.74, 24.42, 24.14, 23.85], [20.93, 20.69, 20.28, 19.82, 19.68, 19.99, 20.61, 21.54, 23.01, 24.78, 26.16, 26.81, 27.07, 27.25, 27.64, 27.94, 27.61, 26.07, 23.89, 22.26, 21.71, 21.71, 21.8, 21.92], [20.57, 20.56, 20.55, 20.57, 20.62, 20.69, 20.8, 21.03, 21.4, 21.9, 22.54, 23.49, 24.6, 25.38, 25.67, 25.65, 25.37, 24.74, 23.85, 23.02, 22.35, 21.74, 21.26, 20.94], [21.56, 21.36, 20.93, 20.44, 20.21, 20.38, 20.81, 21.47, 22.45, 23.65, 24.75, 25.67, 26.49, 27.11, 27.6, 27.88, 27.69, 26.69, 25.2, 23.94, 23.16, 22.6, 22.17, 21.84], [21.17, 21.18, 21.09, 20.95, 20.87, 20.85, 20.89, 21.11, 21.62, 22.31, 22.97, 23.55, 24.11, 24.58, 25.04, 25.43, 25.48, 24.97, 24.14, 23.39, 22.88, 22.47, 22.12, 21.82], [21.81, 21.63, 21.47, 21.35, 21.32, 21.36, 21.5, 21.89, 22.68, 23.71, 24.71, 25.68, 26.61, 27.16, 27.13, 26.73, 26.22, 25.65, 24.97, 24.35, 23.85, 23.4, 23.0, 22.63], [20.81, 20.57, 20.25, 19.92, 19.78, 19.9, 20.21, 20.76, 21.66, 22.81, 23.88, 24.86, 25.78, 26.4, 26.68, 26.67, 26.3, 25.31, 23.96, 22.91, 22.57, 22.54, 22.28, 21.46]], \"windspeed\": [[2.09, 2.06, 1.96, 1.99, 2.09, 2.06, 1.99, 2.2, 2.36, 2.34, 2.33, 2.16, 2.38, 2.7, 2.96, 2.73, 2.72, 2.53, 1.65, 0.86, 0.76, 0.8, 0.76, 0.85], [1.92, 1.91, 1.9, 2.0, 1.9, 1.9, 1.8, 1.8, 2.02, 1.87, 1.79, 1.63, 1.66, 2.1, 2.72, 2.83, 2.63, 2.31, 1.58, 1.03, 0.85, 0.61, 0.6, 0.61], [11.77, 11.31, 11.24, 11.07, 10.57, 10.1, 9.46, 9.32, 9.54, 9.52, 9.89, 9.84, 9.57, 9.7, 9.83, 10.32, 10.62, 10.65, 10.26, 9.57, 9.74, 9.82, 9.79, 9.9], [4.59, 4.62, 4.47, 4.23, 4.03, 3.89, 3.78, 3.81, 4.09, 4.52, 4.81, 4.85, 4.74, 4.59, 4.43, 4.23, 3.9, 3.27, 2.51, 2.02, 2.06, 2.37, 2.64, 2.76], [4.97, 4.96, 4.83, 4.62, 4.46, 4.38, 4.33, 4.33, 4.38, 4.47, 4.55, 4.59, 4.62, 4.66, 4.75, 4.82, 4.72, 4.3, 3.81, 3.54, 3.47, 3.5, 3.54, 3.59], [1.85, 1.98, 1.98, 1.91, 1.84, 1.79, 1.77, 1.86, 2.18, 2.61, 2.91, 2.92, 2.79, 2.64, 2.59, 2.52, 2.28, 1.69, 0.97, 0.61, 0.61, 0.71, 0.82, 0.92], [0.79, 0.85, 0.86, 0.88, 0.89, 0.89, 0.86, 0.85, 0.88, 0.94, 1.0, 1.08, 1.17, 1.22, 1.22, 1.18, 1.12, 1.03, 0.95, 0.86, 0.74, 0.58, 0.42, 0.25], [3.25, 3.05, 2.83, 2.6, 2.41, 2.16, 1.95, 2.13, 3.1, 4.49, 5.5, 5.73, 5.58, 5.38, 5.28, 5.12, 4.74, 3.85, 2.77, 2.16, 2.28, 2.7, 2.95, 2.78], [1.72, 1.75, 1.76, 1.76, 1.75, 1.71, 1.67, 1.66, 1.72, 1.83, 1.87, 1.78, 1.64, 1.5, 1.39, 1.27, 1.14, 0.99, 0.89, 0.86, 0.86, 0.85, 0.86, 0.9], [3.13, 3.22, 3.23, 3.2, 3.18, 3.19, 3.21, 3.23, 3.24, 3.25, 3.26, 3.3, 3.36, 3.32, 3.15, 2.9, 2.66, 2.46, 2.28, 2.15, 2.08, 2.05, 2.06, 2.11], [1.87, 1.77, 1.69, 1.63, 1.63, 1.78, 2.02, 2.2, 2.23, 2.26, 2.4, 2.69, 3.02, 3.2, 3.21, 3.08, 2.77, 2.1, 1.32, 0.98, 1.09, 1.28, 1.34, 1.1]], \"cloudcover\": [[62, 24, 44, 45, 37, 10, 2, 10, 0, 0, 10, 10, 10, 10, 39, 60, 10, 72, 7, 7, 3, 4, 11, 11], [7, 7, 33, 41, 28, 11, 25, 17, 11, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 0, 0, 7, 14, 22], [99, 98, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 80, 33, 15, 15, 0, 0, 0, 0, 0, 0, 96], [38, 39, 39, 39, 39, 38, 36, 32, 22, 9, 0, 0, 0, 0, 0, 0, 0, 1, 3, 7, 11, 17, 23, 30], [59, 64, 61, 55, 51, 50, 51, 51, 47, 42, 39, 40, 43, 44, 40, 34, 30, 27, 25, 25, 26, 30, 33, 34], [38, 16, 15, 24, 29, 23, 13, 7, 4, 4, 8, 17, 30, 39, 40, 37, 33, 26, 18, 14, 13, 15, 25, 47], [56, 68, 79, 89, 95, 89, 78, 72, 76, 84, 85, 69, 47, 30, 24, 23, 23, 19, 16, 17, 22, 30, 43, 61], [7, 8, 15, 32, 42, 32, 23, 20, 27, 39, 44, 33, 15, 4, 4, 10, 14, 10, 4, 0, 0, 0, 0, 0], [43, 44, 56, 76, 88, 87, 79, 68, 49, 27, 12, 10, 17, 20, 14, 6, 0, -1, 0, 0, 0, 0, 0, 1], [29, 31, 33, 35, 38, 39, 41, 40, 35, 28, 21, 15, 15, 15, 13, 12, 11, 9, 8, 8, 7, 8, 10, 11], [85, 88, 74, 52, 38, 41, 52, 60, 57, 50, 43, 34, 26, 21, 22, 26, 28, 21, 11, 5, 3, 5, 16, 44]], \"relativehumidity\": [[79, 80, 81, 82, 83, 84, 83, 68, 65, 62, 58, 54, 49, 46, 49, 51, 46, 50, 62, 65, 66, 69, 71, 73], [94, 95, 95, 96, 95, 95, 93, 83, 72, 68, 64, 60, 56, 53, 51, 50, 50, 52, 60, 63, 68, 71, 74, 75], [99, 99, 99, 99, 99, 99, 99, 99, 99, 97, 94, 86, 82, 77, 75, 74, 72, 70, 74, 78, 84, 92, 97, 96], [94, 93, 94, 94, 94, 94, 93, 90, 83, 74, 66, 62, 60, 59, 57, 57, 59, 67, 78, 86, 89, 89, 90, 92], [70, 70, 70, 71, 71, 73, 74, 74, 71, 67, 63, 58, 54, 50, 49, 49, 50, 53, 58, 62, 64, 66, 68, 70], [88, 90, 91, 92, 93, 93, 92, 90, 82, 71, 64, 60, 59, 59, 56, 54, 56, 63, 73, 80, 80, 77, 75, 74], [95, 95, 95, 95, 96, 95, 95, 95, 93, 92, 90, 86, 83, 81, 80, 80, 82, 84, 87, 90, 92, 93, 95, 95], [84, 85, 87, 90, 93, 94, 94, 93, 87, 79, 73, 68, 64, 62, 58, 56, 57, 63, 72, 80, 82, 83, 84, 84], [85, 85, 85, 85, 85, 84, 84, 83, 80, 76, 73, 71, 70, 69, 67, 66, 66, 67, 70, 73, 74, 76, 78, 78], [86, 87, 87, 88, 88, 87, 86, 84, 80, 75, 71, 67, 63, 61, 61, 63, 66, 68, 72, 75, 77, 79, 80, 82], [91, 92, 93, 94, 95, 96, 96, 94, 90, 83, 77, 72, 69, 66, 65, 65, 67, 72, 78, 82, 82, 81, 81, 85]], \"precipitation_avg\": [0.029, 0.033, 0.029, 0.02, 0.015, 0.022, 0.032, 0.038, 0.041, 0.036, 0.033, 0.032, 0.049, 0.085, 0.032, 0.064, 0.036, 0.03, 0.02, 0.012, 0.005, 0.001, 0.0, 0.02]}',5),(3,'2026-05-27','2026-05-25 09:50:55.912986','{\"models\": [\"NEMSGLOBAL\", \"NEMSGLOBAL_E\", \"AS01\", \"IFS025\", \"ICON\", \"GFS05\", \"MFGLOBAL\", \"UMGLOBAL10\", \"GEM15\", \"AIFS025\", \"IFSHRES\"], \"time\": [\"2026-05-27 00:00\", \"2026-05-27 01:00\", \"2026-05-27 02:00\", \"2026-05-27 03:00\", \"2026-05-27 04:00\", \"2026-05-27 05:00\", \"2026-05-27 06:00\", \"2026-05-27 07:00\", \"2026-05-27 08:00\", \"2026-05-27 09:00\", \"2026-05-27 10:00\", \"2026-05-27 11:00\", \"2026-05-27 12:00\", \"2026-05-27 13:00\", \"2026-05-27 14:00\", \"2026-05-27 15:00\", \"2026-05-27 16:00\", \"2026-05-27 17:00\", \"2026-05-27 18:00\", \"2026-05-27 19:00\", \"2026-05-27 20:00\", \"2026-05-27 21:00\", \"2026-05-27 22:00\", \"2026-05-27 23:00\"], \"precipitation\": [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.5, 0.7, 0.6, 0.4, 0.2, 0.0, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.03, 0.29, 0.62, 0.83, 0.78, 0.6, 0.47, 0.46, 0.5, 0.5, 0.4, 0.25, 0.13, 0.07], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.03, 0.08, 0.1, 0.07, 0.01, 0.0, 0.07, 0.18, 0.27, 0.29, 0.29, 0.27, 0.21, 0.12, 0.07, 0.05, 0.05, 0.1, 0.21], [0.12, 0.2, 0.3, 0.4, 0.43, 0.36, 0.21, 0.1, 0.05, 0.02, 0.0, 0.0, 0.0, 0.0, 0.01, 0.02, 0.07, 0.17, 0.31, 0.4, 0.41, 0.38, 0.33, 0.25], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.04, 0.1, 0.13, 0.1, 0.04, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.02, 0.04, 0.07, 0.09, 0.11, 0.13, 0.15, 0.16, 0.17, 0.18, 0.2, 0.2, 0.19, 0.16, 0.13, 0.11], [0.41, 0.57, 0.59, 0.53, 0.43, 0.29, 0.1, 0.0, 0.05, 0.17, 0.27, 0.3, 0.31, 0.3, 0.25, 0.18, 0.17, 0.29, 0.47, 0.6, 0.65, 0.66, 0.6, 0.42]], \"temperature\": [[24.34, 23.75, 23.22, 22.74, 22.33, 21.99, 22.02, 25.29, 27.37, 28.36, 27.47, 26.85, 26.64, 26.64, 26.48, 26.27, 25.99, 26.2, 25.94, 25.12, 24.74, 24.43, 24.17, 23.86], [23.93, 23.4, 22.88, 22.36, 21.87, 21.51, 21.66, 24.62, 26.37, 27.36, 26.41, 26.96, 28.13, 27.92, 27.15, 27.01, 26.85, 27.71, 26.94, 25.64, 24.72, 24.03, 23.47, 22.94], [19.82, 19.98, 19.89, 19.73, 19.66, 19.68, 19.72, 19.72, 19.85, 20.48, 21.91, 24.61, 26.35, 27.2, 27.6, 27.78, 27.6, 27.1, 25.8, 23.19, 22.14, 22.72, 22.95, 21.94], [19.74, 19.59, 19.27, 18.92, 18.9, 19.34, 20.11, 21.13, 22.6, 24.31, 25.6, 26.17, 26.31, 26.25, 26.11, 25.77, 25.01, 23.48, 21.54, 20.07, 19.52, 19.45, 19.37, 19.1], [23.6, 23.35, 23.05, 22.76, 22.61, 22.6, 22.73, 23.13, 23.98, 25.1, 26.07, 26.79, 27.35, 27.65, 27.61, 27.29, 26.8, 26.05, 25.11, 24.31, 23.77, 23.36, 23.0, 22.66], [22.13, 22.17, 21.79, 21.25, 21.05, 21.37, 22.05, 23.04, 24.6, 26.48, 27.95, 28.75, 29.15, 29.15, 28.71, 27.87, 26.85, 25.5, 23.95, 22.82, 22.52, 22.64, 22.53, 21.85], [20.74, 20.61, 20.54, 20.55, 20.64, 20.79, 21.02, 21.43, 22.09, 22.93, 23.83, 24.89, 26.01, 26.75, 26.91, 26.69, 26.24, 25.5, 24.53, 23.65, 22.97, 22.39, 21.91, 21.54], [21.63, 21.52, 21.51, 21.61, 21.77, 21.89, 22.08, 22.61, 23.74, 25.22, 26.54, 27.57, 28.44, 29.08, 29.58, 29.86, 29.58, 28.33, 26.53, 25.05, 24.24, 23.74, 23.44, 23.38], [21.59, 21.43, 21.33, 21.29, 21.34, 21.44, 21.63, 22.03, 22.78, 23.74, 24.64, 25.45, 26.19, 26.71, 26.99, 27.03, 26.7, 25.74, 24.41, 23.29, 22.6, 22.11, 21.79, 21.7], [22.32, 22.08, 21.93, 21.85, 21.88, 21.98, 22.18, 22.61, 23.41, 24.43, 25.4, 26.33, 27.21, 27.69, 27.55, 27.02, 26.37, 25.65, 24.83, 24.08, 23.48, 22.97, 22.5, 22.07], [20.43, 19.65, 19.31, 19.24, 19.38, 19.74, 20.32, 21.08, 22.09, 23.28, 24.36, 25.3, 26.13, 26.67, 26.91, 26.86, 26.3, 24.87, 22.94, 21.4, 20.64, 20.27, 20.02, 19.86]], \"windspeed\": [[0.89, 1.14, 1.22, 1.22, 1.2, 1.2, 1.3, 0.67, 0.95, 0.5, 1.28, 1.8, 1.64, 1.78, 1.97, 2.1, 1.92, 1.75, 1.27, 1.08, 0.92, 0.8, 0.6, 0.36], [0.57, 0.5, 0.58, 0.76, 0.76, 0.76, 0.73, 0.5, 0.78, 1.49, 1.44, 1.53, 1.77, 2.14, 2.55, 2.48, 2.4, 2.33, 1.92, 1.46, 1.3, 1.2, 1.1, 1.0], [9.76, 9.33, 9.07, 8.81, 8.78, 8.46, 8.07, 7.66, 7.52, 7.1, 7.07, 7.58, 7.72, 7.19, 6.48, 5.8, 5.53, 5.33, 4.9, 4.42, 5.02, 5.43, 5.69, 5.55], [2.84, 2.88, 2.85, 2.77, 2.72, 2.72, 2.74, 2.79, 2.94, 3.14, 3.14, 2.75, 2.16, 1.66, 1.35, 1.15, 1.08, 1.23, 1.58, 1.77, 1.53, 1.31, 1.41, 1.66], [3.67, 3.68, 3.58, 3.42, 3.26, 3.08, 2.9, 2.77, 2.74, 2.85, 3.01, 3.12, 3.2, 3.2, 3.12, 2.96, 2.72, 2.3, 1.8, 1.48, 1.49, 1.72, 1.92, 1.99], [1.01, 1.04, 0.98, 0.86, 0.81, 0.89, 1.07, 1.3, 1.61, 1.94, 2.15, 2.16, 2.04, 1.87, 1.66, 1.39, 1.12, 0.82, 0.56, 0.5, 0.57, 0.66, 0.73, 0.8], [0.07, 0.1, 0.14, 0.15, 0.14, 0.11, 0.12, 0.22, 0.41, 0.64, 0.82, 0.96, 1.06, 1.1, 1.06, 0.94, 0.8, 0.62, 0.4, 0.2, 0.09, 0.23, 0.36, 0.42], [2.44, 2.28, 2.58, 3.06, 3.28, 2.84, 2.15, 1.84, 2.57, 4.02, 5.07, 5.14, 4.73, 4.3, 4.08, 3.85, 3.45, 2.77, 2.24, 2.22, 2.3, 2.33, 2.4, 2.63], [0.95, 0.99, 0.98, 0.95, 0.92, 0.91, 0.9, 0.89, 0.88, 0.88, 0.9, 0.93, 0.95, 0.91, 0.74, 0.5, 0.3, 0.19, 0.22, 0.3, 0.36, 0.39, 0.4, 0.41], [2.19, 2.24, 2.21, 2.16, 2.1, 2.06, 2.03, 1.97, 1.87, 1.76, 1.66, 1.59, 1.54, 1.48, 1.37, 1.24, 1.14, 1.09, 1.08, 1.06, 1.03, 1.0, 0.99, 1.01], [0.76, 0.54, 0.37, 0.32, 0.4, 0.47, 0.65, 0.89, 1.19, 1.56, 1.81, 1.79, 1.61, 1.5, 1.6, 1.75, 1.7, 1.4, 1.39, 1.6, 1.45, 1.12, 0.92, 0.72]], \"cloudcover\": [[7, 0, 0, 13, 0, 0, 0, 0, 0, 65, 85, 93, 97, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100], [27, 14, 16, 15, 8, 0, 0, 0, 10, 10, 82, 81, 13, 61, 74, 72, 89, 98, 53, 8, 5, 10, 10, 10], [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 97, 15, 15, 15, 15, 15, 15, 0, 0, 0, 0, 15, 71, 20], [37, 43, 43, 42, 39, 34, 29, 23, 14, 6, 0, 0, 0, 0, 0, 0, 0, 21, 50, 69, 66, 53, 43, 40], [34, 36, 38, 41, 44, 43, 42, 43, 45, 49, 53, 56, 59, 61, 61, 61, 60, 55, 48, 43, 38, 36, 38, 48], [76, 98, 106, 106, 96, 67, 30, 5, 6, 20, 30, 23, 12, 12, 37, 74, 93, 69, 27, 6, 28, 70, 100, 100], [84, 100, 104, 102, 98, 92, 84, 78, 77, 77, 71, 50, 22, 3, 6, 10, 13, 9, 3, 0, 5, 13, 20, 21], [0, 1, 1, 1, 3, 6, 11, 16, 20, 23, 24, 16, 6, 1, 7, 18, 24, 18, 7, 0, 0, 0, 0, 0], [2, 8, 19, 33, 44, 48, 50, 48, 40, 29, 20, 15, 14, 12, 7, 2, 0, 3, 8, 12, 7, 0, 0, 14], [13, 16, 18, 21, 24, 26, 28, 29, 27, 24, 22, 19, 16, 14, 11, 10, 9, 8, 8, 9, 10, 12, 15, 17], [80, 100, 84, 50, 27, 25, 33, 42, 50, 59, 61, 47, 25, 12, 16, 28, 35, 30, 20, 12, 5, 1, 1, 9]], \"relativehumidity\": [[75, 77, 78, 80, 80, 81, 84, 74, 61, 58, 62, 65, 67, 68, 69, 70, 72, 74, 79, 79, 80, 82, 82, 83], [77, 79, 81, 82, 83, 84, 86, 79, 69, 64, 67, 66, 62, 62, 64, 65, 67, 64, 67, 71, 76, 81, 84, 88], [99, 99, 99, 99, 99, 99, 99, 99, 99, 97, 94, 83, 74, 68, 65, 63, 63, 64, 70, 80, 84, 82, 83, 90], [94, 96, 97, 98, 97, 95, 92, 87, 80, 71, 65, 62, 62, 63, 64, 66, 71, 79, 89, 96, 98, 98, 97, 97], [72, 73, 74, 76, 77, 78, 78, 78, 74, 70, 65, 62, 59, 58, 57, 58, 60, 64, 69, 73, 75, 76, 77, 78], [74, 76, 79, 84, 88, 88, 87, 84, 76, 65, 58, 54, 53, 55, 58, 64, 70, 73, 77, 79, 77, 75, 75, 78], [96, 97, 97, 97, 98, 98, 98, 98, 96, 93, 90, 85, 79, 76, 75, 75, 78, 82, 88, 93, 94, 95, 96, 96], [85, 85, 83, 82, 81, 81, 82, 82, 76, 69, 63, 58, 54, 52, 49, 47, 49, 56, 67, 75, 75, 72, 70, 69], [78, 79, 79, 79, 79, 79, 79, 79, 76, 73, 70, 66, 63, 62, 61, 62, 64, 67, 73, 77, 78, 78, 79, 78], [83, 84, 85, 86, 86, 86, 86, 84, 81, 76, 72, 69, 66, 64, 64, 67, 69, 72, 75, 78, 79, 80, 81, 82], [91, 95, 96, 96, 96, 97, 97, 96, 90, 83, 77, 74, 71, 69, 69, 70, 73, 81, 91, 99, 100, 99, 97, 96]], \"precipitation_avg\": [0.048, 0.07, 0.081, 0.085, 0.078, 0.062, 0.035, 0.018, 0.017, 0.022, 0.052, 0.114, 0.175, 0.194, 0.175, 0.141, 0.116, 0.146, 0.149, 0.161, 0.155, 0.136, 0.117, 0.096]}',5),(4,'2026-05-28','2026-05-25 09:50:55.932322','{\"models\": [\"NEMSGLOBAL\", \"NEMSGLOBAL_E\", \"AS01\", \"IFS025\", \"ICON\", \"GFS05\", \"MFGLOBAL\", \"UMGLOBAL10\", \"GEM15\", \"AIFS025\", \"IFSHRES\"], \"time\": [\"2026-05-28 00:00\", \"2026-05-28 01:00\", \"2026-05-28 02:00\", \"2026-05-28 03:00\", \"2026-05-28 04:00\", \"2026-05-28 05:00\", \"2026-05-28 06:00\", \"2026-05-28 07:00\", \"2026-05-28 08:00\", \"2026-05-28 09:00\", \"2026-05-28 10:00\", \"2026-05-28 11:00\", \"2026-05-28 12:00\", \"2026-05-28 13:00\", \"2026-05-28 14:00\", \"2026-05-28 15:00\", \"2026-05-28 16:00\", \"2026-05-28 17:00\", \"2026-05-28 18:00\", \"2026-05-28 19:00\", \"2026-05-28 20:00\", \"2026-05-28 21:00\", \"2026-05-28 22:00\", \"2026-05-28 23:00\"], \"precipitation\": [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.0, 1.5, 0.9, 0.4, 0.3, 0.4, 0.3, 0.3, 0.3, 0.4, 0.3, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.3, 0.6, 0.5, 0.5, 2.0, 1.4, 0.9, 0.4, 0.3, 0.0, 0.0, 0.0, 0.2, 0.3, 0.4, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.0, 0.2, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.03, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.23, 0.33, 0.37, 0.37, 0.33, 0.26, 0.15, 0.07, 0.03, 0.01, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.04, 0.1, 0.17, 0.25, 0.34, 0.37, 0.28, 0.14, 0.03, 0.0, 0.0, 0.0, 0.0], [0.37, 0.53, 0.73, 0.93, 1.0, 0.78, 0.42, 0.27, 0.55, 1.03, 1.33, 1.27, 1.04, 0.83, 0.73, 0.66, 0.6, 0.55, 0.52, 0.53, 0.64, 0.79, 0.87, 0.81], [0.14, 0.1, 0.2, 0.35, 0.43, 0.35, 0.19, 0.07, 0.03, 0.03, 0.03, 0.03, 0.03, 0.03, 0.0, 0.0, 0.0, 0.16, 0.37, 0.5, 0.45, 0.31, 0.23, 0.29], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.04, 0.11, 0.17, 0.22, 0.26, 0.3, 0.32, 0.33, 0.37, 0.49, 0.65, 0.7, 0.56, 0.32, 0.13, 0.06, 0.04, 0.03, 0.02, 0.01, 0.0, 0.0], [0.08, 0.07, 0.07, 0.08, 0.1, 0.13, 0.17, 0.2, 0.22, 0.22, 0.23, 0.24, 0.26, 0.27, 0.28, 0.29, 0.3, 0.32, 0.33, 0.33, 0.31, 0.27, 0.23, 0.21], [0.18, 0.0, 0.0, 0.0, 0.03, 0.18, 0.37, 0.47, 0.38, 0.21, 0.1, 0.11, 0.19, 0.27, 0.32, 0.37, 0.47, 0.68, 0.93, 1.03, 0.85, 0.51, 0.23, 0.1]], \"temperature\": [[23.5, 23.13, 22.73, 22.39, 22.1, 21.85, 21.89, 23.33, 23.89, 24.46, 24.37, 24.5, 24.67, 24.73, 24.74, 24.66, 24.47, 24.2, 23.92, 23.18, 22.64, 22.18, 21.77, 21.45], [22.48, 22.26, 22.23, 22.06, 21.91, 21.93, 22.14, 22.4, 22.71, 22.92, 23.0, 23.13, 23.31, 24.05, 23.8, 23.91, 23.81, 23.63, 23.3, 22.53, 21.94, 21.42, 21.34, 21.51], [20.6, 20.42, 20.62, 20.29, 20.1, 20.05, 20.12, 20.26, 20.61, 21.27, 22.28, 22.17, 23.1, 25.66, 27.1, 27.5, 27.12, 26.15, 24.66, 22.78, 21.94, 21.32, 20.72, 20.4], [18.83, 18.61, 18.42, 18.28, 18.32, 18.46, 18.79, 19.64, 21.53, 23.95, 25.72, 26.28, 26.19, 26.01, 26.03, 25.97, 25.47, 24.18, 22.46, 21.06, 20.3, 19.87, 19.51, 19.15], [22.38, 22.12, 21.87, 21.64, 21.53, 21.5, 21.57, 21.91, 22.75, 23.86, 24.68, 24.92, 24.87, 24.81, 24.89, 24.97, 24.88, 24.52, 23.99, 23.42, 22.79, 22.13, 21.58, 21.22], [20.95, 20.23, 19.79, 19.55, 19.63, 20.19, 21.07, 21.99, 22.81, 23.66, 24.63, 25.99, 27.48, 28.39, 28.45, 27.94, 26.93, 25.12, 22.82, 21.08, 20.41, 20.29, 20.22, 20.05], [21.28, 21.09, 20.99, 20.97, 21.0, 20.99, 21.02, 21.32, 22.08, 23.12, 24.06, 24.82, 25.49, 25.97, 26.28, 26.4, 26.14, 25.23, 23.95, 22.88, 22.27, 21.88, 21.62, 21.49], [23.51, 23.5, 23.09, 22.55, 22.27, 22.38, 22.76, 23.49, 24.76, 26.38, 27.82, 29.0, 30.0, 30.56, 30.54, 30.07, 29.32, 28.18, 26.75, 25.52, 24.67, 24.02, 23.5, 23.08], [21.77, 21.71, 21.31, 20.78, 20.5, 20.63, 21.01, 21.55, 22.34, 23.28, 24.02, 24.37, 24.51, 24.6, 24.77, 24.88, 24.73, 24.11, 23.23, 22.41, 21.76, 21.19, 20.73, 20.41], [21.69, 21.39, 21.17, 21.04, 21.0, 21.03, 21.15, 21.49, 22.16, 23.04, 23.87, 24.67, 25.43, 25.83, 25.67, 25.16, 24.55, 23.89, 23.14, 22.48, 21.97, 21.56, 21.19, 20.85], [19.81, 19.73, 19.48, 19.19, 19.06, 19.05, 19.2, 19.85, 21.44, 23.53, 25.14, 25.84, 26.06, 26.13, 26.25, 26.22, 25.76, 24.53, 22.88, 21.56, 20.92, 20.62, 20.41, 20.22]], \"windspeed\": [[0.32, 0.3, 0.4, 0.51, 0.51, 0.61, 0.51, 0.51, 1.2, 1.75, 2.02, 1.75, 1.7, 1.61, 1.57, 1.57, 1.7, 1.62, 1.32, 1.1, 1.02, 0.95, 0.76, 0.72], [0.9, 0.95, 0.95, 0.85, 0.85, 0.85, 0.85, 0.91, 0.9, 1.36, 1.66, 1.71, 1.55, 1.62, 1.79, 1.75, 1.71, 1.71, 1.58, 1.32, 1.2, 1.1, 1.0, 0.91], [5.87, 6.41, 6.4, 6.03, 6.02, 5.59, 5.31, 5.02, 5.02, 4.74, 3.61, 3.76, 3.58, 3.49, 3.16, 3.69, 4.22, 4.18, 4.1, 3.55, 3.75, 3.49, 3.58, 3.45], [2.02, 2.28, 2.25, 2.07, 1.94, 1.96, 2.03, 1.99, 1.8, 1.56, 1.35, 1.15, 1.03, 1.02, 1.05, 1.04, 0.95, 0.7, 0.42, 0.36, 0.37, 0.37, 0.45, 0.68], [2.03, 2.06, 2.08, 2.06, 1.98, 1.82, 1.6, 1.39, 1.28, 1.34, 1.44, 1.4, 1.26, 1.08, 0.84, 0.55, 0.36, 0.32, 0.35, 0.36, 0.31, 0.27, 0.32, 0.46], [0.89, 0.92, 0.84, 0.7, 0.61, 0.54, 0.47, 0.45, 0.46, 0.52, 0.67, 1.02, 1.43, 1.62, 1.43, 1.0, 0.5, 0.38, 1.16, 1.7, 1.76, 1.55, 1.32, 1.15], [0.43, 0.41, 0.38, 0.4, 0.42, 0.33, 0.22, 0.2, 0.31, 0.61, 0.85, 0.94, 0.94, 0.92, 0.89, 0.84, 0.76, 0.69, 0.65, 0.63, 0.57, 0.53, 0.5, 0.37], [2.93, 3.1, 3.0, 2.74, 2.47, 2.22, 1.96, 1.79, 2.04, 2.79, 3.37, 3.35, 2.99, 2.6, 2.32, 2.08, 1.66, 0.77, 1.19, 2.14, 2.32, 2.12, 2.0, 2.11], [0.5, 0.58, 0.54, 0.44, 0.36, 0.32, 0.28, 0.22, 0.2, 0.33, 0.45, 0.43, 0.36, 0.3, 0.25, 0.2, 0.14, 0.05, 0.23, 0.36, 0.37, 0.37, 0.4, 0.42], [1.04, 1.06, 1.05, 1.03, 1.0, 0.99, 0.98, 0.94, 0.86, 0.76, 0.67, 0.6, 0.55, 0.5, 0.46, 0.44, 0.45, 0.51, 0.59, 0.63, 0.61, 0.56, 0.51, 0.48], [0.49, 0.4, 0.34, 0.29, 0.32, 0.55, 0.87, 0.89, 0.59, 1.14, 1.81, 2.04, 2.02, 1.94, 1.87, 1.74, 1.5, 1.05, 0.63, 0.61, 0.56, 0.41, 0.32, 0.27]], \"cloudcover\": [[100, 100, 100, 100, 100, 100, 75, 76, 92, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100], [10, 71, 84, 96, 26, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 83, 85, 82, 82, 100, 100], [86, 100, 100, 100, 100, 100, 100, 100, 100, 100, 99, 73, 15, 15, 15, 15, 15, 65, 0, 0, 0, 44, 91, 97], [41, 43, 44, 45, 47, 49, 50, 47, 33, 13, 0, 0, 0, 0, 0, 0, 0, 12, 30, 43, 44, 41, 43, 63], [63, 73, 71, 65, 60, 58, 57, 58, 59, 60, 62, 62, 63, 62, 58, 52, 50, 52, 56, 58, 51, 42, 37, 41], [89, 82, 86, 94, 100, 100, 98, 97, 96, 95, 95, 96, 98, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100], [21, 29, 52, 82, 98, 84, 57, 37, 36, 43, 45, 34, 19, 8, 2, 0, 1, 11, 26, 36, 31, 22, 21, 37], [0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 1, 9, 23, 32, 46, 66, 73, 54, 23, 0, -1, 0, 0, 0], [37, 56, 68, 77, 80, 73, 60, 48, 38, 29, 24, 24, 27, 32, 36, 41, 44, 41, 36, 32, 27, 22, 20, 22], [21, 24, 26, 27, 29, 30, 31, 32, 30, 28, 26, 23, 21, 20, 18, 18, 18, 18, 18, 20, 21, 23, 25, 27], [22, 32, 34, 33, 30, 23, 15, 13, 22, 38, 47, 42, 31, 22, 18, 33, 40, 32, 16, 14, 10, 5, 2, 1]], \"relativehumidity\": [[85, 86, 87, 89, 90, 91, 92, 89, 86, 80, 78, 77, 77, 77, 77, 77, 78, 81, 84, 85, 88, 91, 94, 96], [91, 93, 94, 96, 98, 98, 97, 96, 91, 88, 86, 87, 86, 84, 83, 83, 83, 84, 88, 91, 95, 98, 97, 97], [97, 99, 99, 99, 99, 99, 99, 98, 96, 93, 93, 93, 89, 75, 66, 61, 63, 70, 76, 85, 89, 92, 96, 98], [97, 97, 98, 98, 98, 98, 98, 95, 85, 72, 62, 59, 59, 60, 60, 61, 64, 72, 81, 89, 92, 94, 95, 96], [78, 79, 80, 81, 81, 82, 83, 83, 80, 76, 74, 74, 76, 77, 76, 74, 73, 75, 78, 81, 85, 90, 93, 93], [84, 89, 91, 91, 92, 91, 90, 89, 87, 84, 81, 73, 64, 58, 57, 60, 65, 73, 83, 91, 93, 93, 93, 93], [96, 97, 96, 96, 96, 96, 97, 97, 94, 92, 89, 86, 83, 81, 78, 77, 78, 82, 88, 94, 95, 96, 96, 95], [69, 71, 73, 76, 79, 80, 80, 79, 73, 65, 58, 52, 47, 45, 45, 48, 53, 59, 68, 75, 77, 78, 79, 79], [78, 80, 84, 89, 93, 93, 91, 89, 86, 84, 83, 82, 82, 82, 81, 80, 81, 83, 87, 91, 91, 91, 92, 92], [82, 83, 84, 85, 86, 86, 87, 86, 83, 79, 76, 73, 70, 69, 69, 72, 74, 77, 80, 83, 85, 85, 86, 87], [95, 94, 94, 95, 95, 97, 99, 97, 89, 78, 70, 68, 69, 70, 69, 68, 70, 78, 89, 97, 99, 97, 95, 94]], \"precipitation_avg\": [0.073, 0.064, 0.122, 0.188, 0.203, 0.196, 0.328, 0.246, 0.355, 0.302, 0.251, 0.253, 0.291, 0.264, 0.274, 0.268, 0.273, 0.255, 0.253, 0.229, 0.209, 0.173, 0.142, 0.128]}',5);
/*!40000 ALTER TABLE `station_weatherforecast` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'iot_monitor'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-05 12:58:34
