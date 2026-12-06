CREATE DATABASE  IF NOT EXISTS `ngo_management_system` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `ngo_management_system`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: ngo_management_system
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `beneficiaries`
--

DROP TABLE IF EXISTS `beneficiaries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `beneficiaries` (
  `beneficiary_id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `beneficiary_name` varchar(100) NOT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `required_category` varchar(50) DEFAULT NULL,
  `required_quantity` decimal(10,2) DEFAULT '0.00',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`beneficiary_id`),
  KEY `ngo_id` (`ngo_id`),
  CONSTRAINT `beneficiaries_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngos` (`ngo_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `beneficiaries`
--

LOCK TABLES `beneficiaries` WRITE;
/*!40000 ALTER TABLE `beneficiaries` DISABLE KEYS */;
INSERT INTO `beneficiaries` VALUES (1,1,'Rahul Patil','9876543211','Amravati Maharashtra','Clothes',5.00,'2026-10-09 16:50:01'),(2,1,'Priya Deshmukh','9876543210','Warud','Books',3.00,'2026-10-09 17:11:12'),(3,9,'sneha varma','9675745659','Warud','Books',10.00,'2026-10-10 14:43:27'),(4,1,'Amit Kumar','	9876543212','Warud','Books',2.00,'2026-11-24 10:36:51');
/*!40000 ALTER TABLE `beneficiaries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `distributions`
--

DROP TABLE IF EXISTS `distributions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `distributions` (
  `distribution_id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `beneficiary_id` int NOT NULL,
  `category` varchar(50) NOT NULL,
  `quantity` decimal(10,2) NOT NULL,
  `distribution_date` date NOT NULL,
  `remarks` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`distribution_id`),
  KEY `ngo_id` (`ngo_id`),
  KEY `beneficiary_id` (`beneficiary_id`),
  CONSTRAINT `distributions_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngos` (`ngo_id`),
  CONSTRAINT `distributions_ibfk_2` FOREIGN KEY (`beneficiary_id`) REFERENCES `beneficiaries` (`beneficiary_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `distributions`
--

LOCK TABLES `distributions` WRITE;
/*!40000 ALTER TABLE `distributions` DISABLE KEYS */;
INSERT INTO `distributions` VALUES (1,1,1,'Clothes',100.00,'2026-09-10','Clothes distributed to beneficiary','2026-10-09 16:59:17'),(2,9,3,'Books',10.00,'2026-10-10','Food distributed successfully to the beneficiary.','2026-10-10 14:48:08'),(3,9,3,'Clothes',1.00,'2026-10-27','Distribution functionality testing','2026-10-27 05:45:36'),(4,1,2,'Clothes',2.00,'2026-11-10','','2026-11-10 15:40:49'),(5,1,4,'Books',2.00,'2026-11-24','Books distributed to Amit Kumar for testing','2026-11-24 10:42:22');
/*!40000 ALTER TABLE `distributions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `donations`
--

DROP TABLE IF EXISTS `donations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donations` (
  `donation_id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `donor_id` int NOT NULL,
  `category` varchar(50) NOT NULL,
  `donation_type` varchar(20) NOT NULL,
  `quantity` decimal(10,2) DEFAULT '0.00',
  `amount` decimal(10,2) DEFAULT '0.00',
  `donation_date` date NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`donation_id`),
  KEY `ngo_id` (`ngo_id`),
  KEY `donor_id` (`donor_id`),
  CONSTRAINT `donations_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngos` (`ngo_id`),
  CONSTRAINT `donations_ibfk_2` FOREIGN KEY (`donor_id`) REFERENCES `donors` (`donor_id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donations`
--

LOCK TABLES `donations` WRITE;
/*!40000 ALTER TABLE `donations` DISABLE KEYS */;
INSERT INTO `donations` VALUES (1,1,1,'Clothes','Goods',100.00,0.00,'2026-09-10','Clothes donation for needy people','2026-10-09 06:13:35'),(3,9,4,'Clothes','Goods',9.00,0.00,'2026-09-01','clothes for needy girls','2026-10-10 14:34:30'),(4,1,2,'Clothes','Goods',10.00,0.00,'2026-11-23','Donation integration testing','2026-11-23 14:50:08'),(5,1,2,'Clothes','Goods',10.00,0.00,'2026-11-23','Donation inventory integration test','2026-11-23 17:06:23'),(6,1,2,'Clothes','Goods',10.00,0.00,'2026-11-23','','2026-11-23 17:08:13'),(7,1,2,'Financial Donations','Money',0.00,1000.00,'2026-11-23','','2026-11-23 17:11:07'),(8,1,2,'Financial Donations','Money',0.00,500.00,'2026-11-24','','2026-11-24 10:18:36'),(9,1,2,'Clothes','Goods',5.00,0.00,'2026-11-24','','2026-11-24 10:25:16'),(10,1,2,'Books','Goods',5.00,0.00,'2026-11-24','','2026-11-24 10:25:58'),(11,1,1,'Books','Goods',10.00,0.00,'2026-12-04','','2026-12-04 15:09:18');
/*!40000 ALTER TABLE `donations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `donors`
--

DROP TABLE IF EXISTS `donors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donors` (
  `donor_id` int NOT NULL AUTO_INCREMENT,
  `donor_name` varchar(100) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`donor_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donors`
--

LOCK TABLES `donors` WRITE;
/*!40000 ALTER TABLE `donors` DISABLE KEYS */;
INSERT INTO `donors` VALUES (1,'Rahul Patil','rahul.test@example.com','9876543210','Nagpur ,Maharashtra','2026-10-09 05:52:08'),(2,'Smita Sharma','smitasharma@gmail.com','9878767776','Warud ,Amravati','2026-10-09 06:01:44'),(3,'Amit Sharma','amitsharma123@gmail.com','9678833443','Thane,Maharashtra','2026-10-10 14:19:25'),(4,'Snehal  Kumar','snehal@342gmail.com','9456781234','Amaravti, Maharashtra','2026-10-10 14:32:26');
/*!40000 ALTER TABLE `donors` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inventory`
--

DROP TABLE IF EXISTS `inventory`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory` (
  `inventory_id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `category` varchar(50) NOT NULL,
  `received_quantity` decimal(10,2) DEFAULT '0.00',
  `transferred_quantity` decimal(10,2) DEFAULT '0.00',
  `distributed_quantity` decimal(10,2) DEFAULT '0.00',
  `remaining_quantity` decimal(10,2) DEFAULT '0.00',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`inventory_id`),
  KEY `ngo_id` (`ngo_id`),
  CONSTRAINT `inventory_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngos` (`ngo_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventory`
--

LOCK TABLES `inventory` WRITE;
/*!40000 ALTER TABLE `inventory` DISABLE KEYS */;
INSERT INTO `inventory` VALUES (1,1,'Clothes',125.00,28.00,2.00,95.00,'2026-12-04 15:26:30'),(2,9,'Clothes',9.00,5.00,4.00,0.00,'2026-10-10 14:36:19'),(3,2,'Clothes',28.00,0.00,0.00,28.00,'2026-12-04 15:26:30'),(4,1,'Books',15.00,1.00,2.00,12.00,'2026-12-04 15:29:49'),(5,2,'Books',1.00,0.00,0.00,1.00,'2026-12-04 15:29:49');
/*!40000 ALTER TABLE `inventory` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ngos`
--

DROP TABLE IF EXISTS `ngos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ngos` (
  `ngo_id` int NOT NULL AUTO_INCREMENT,
  `ngo_name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `phone` varchar(15) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`ngo_id`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ngos`
--

LOCK TABLES `ngos` WRITE;
/*!40000 ALTER TABLE `ngos` DISABLE KEYS */;
INSERT INTO `ngos` VALUES (1,'Helping Hands NGO','harshadasalode@gmail.com','9876543210','Amravati Maharashtra','helpinghands','scrypt:32768:8:1$YZYb610zOcfUKiS3$0d72bf8559f2fe9dfed0eddad17833cdc5cf3b2424bbb006d7d9189a47bd330aa968486601c7f8428ce84a8032b7408d2faca47e0df5c54016bc7f32ee3977ee','2026-10-08 18:01:30'),(2,'Care support NGO ','harshadasalode2003@gmail.com','9876501234','Pune Maharashtra','caresupport','scrypt:32768:8:1$g7ZUFV3ZnjLHtGFm$bc55fe29cb8c9bd31ecfef00050efc250ea799a56f82e2182a4a5c56b84e0dbb5c90a7004e7584f68d6ad6144ca7f7933b0474cc9f58ce7aa6c596f86633a6bd','2026-10-10 10:05:47'),(9,'HelpAge India','helpageindia@gmail.com','9876512345','Mumbai,Maharashtra','helpage','Help@123','2026-10-10 14:11:28'),(13,'Test NGO','testngo123@gmail.com','9876543210','Pune ,Maharashtra','testngo2026','testngo@123','2026-11-24 11:03:32'),(14,'Sunrise Helping NGO','sunrisehelping2026@gmail.com','9000000001','	Warud, Amravati, Maharashtra','sunrise2026','Sunrise@123','2026-11-24 11:42:06');
/*!40000 ALTER TABLE `ngos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `password_reset_otps`
--

DROP TABLE IF EXISTS `password_reset_otps`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `password_reset_otps` (
  `reset_id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `otp_hash` varchar(255) NOT NULL,
  `expires_at` datetime NOT NULL,
  `attempts` int DEFAULT '0',
  `used` tinyint DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`reset_id`),
  KEY `ngo_id` (`ngo_id`),
  CONSTRAINT `password_reset_otps_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngos` (`ngo_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `password_reset_otps`
--

LOCK TABLES `password_reset_otps` WRITE;
/*!40000 ALTER TABLE `password_reset_otps` DISABLE KEYS */;
INSERT INTO `password_reset_otps` VALUES (1,1,'scrypt:32768:8:1$e51TIfqE3xKJE4x0$b311f36563a4fcec8378baca90eb978139e6ac1c64769fe4b0d830910b18a37f6b8baef75184ca0890935b4b7fc470f055e82a5f1439c3a128b775b30af26ee9','2026-12-02 23:37:31',0,1,'2026-12-02 17:57:31'),(2,1,'scrypt:32768:8:1$RZehu7kekt2EChrH$4b581df9d5d59f77910c873ed80864d3ee25dc057b97319b3e97c51a2e5850c9f426888f908f6076adbfabccf1a940967d50d8e88d67002d479dbce588b70520','2026-12-02 23:42:30',4,1,'2026-12-02 18:02:30'),(3,1,'scrypt:32768:8:1$WqcsATiLWbDB9AvT$f356ec10a83cb079dad681820646469a2c9537c252a8937b65f355c14e62a782efe3eb0b1ef7c2a3576bcbe3c88af809f566cc8e4ca96907ed2b39e48336a7c8','2026-12-02 23:46:50',0,1,'2026-12-02 18:06:49'),(4,1,'scrypt:32768:8:1$V6MPw89f3rGuMuHR$bba060ae8d22f9c0cf2e0f4051212d7ecfe85a641c6be9c7cf6818ea3b1c4fc6a72483458fd97117ed9536bf4f2e78f0ec05605f27cc72b42338626f501f12cc','2026-12-02 23:46:52',4,1,'2026-12-02 18:06:52'),(5,1,'scrypt:32768:8:1$DrOfu5BDQHXs6o5z$1b004ef6f3f64128a585197c78067f89c4f2a8e1e8359eb8a51339ac470f70b84ee5a99076e4171ce1f0cc0c2b510207e874bb8da5df3f92d19c8e698f7f9044','2026-12-04 13:48:00',0,1,'2026-12-04 08:07:59'),(6,1,'scrypt:32768:8:1$MFAKmN7hhDpC9zma$d39d1f5e780eacd9716129419e10f01bbf395c9cd09c15c5cd26cf3172a5db30f023aa58667e2f921dff861dbba65c0c00e0eb0ec5eb13022e9b283e47f31d64','2026-12-04 15:11:33',0,1,'2026-12-04 09:31:33'),(7,1,'scrypt:32768:8:1$wj86TUaQAf5NcwtP$8a596e2810aa4a604198d0a46d27e70621f75d3e833eb56626afbcbe30a9797838b888d200577ad23e22135ba710d038447a0fa7af2660e0e3300b386303ca91','2026-12-04 15:12:10',0,1,'2026-12-04 09:32:10'),(8,2,'scrypt:32768:8:1$hrCoPfl87t8EhAvi$42924aa96d12459d927f71912082eb6ac8538ddeec2b1d9306b03d21c342ab0e97977fcb231a7277b3c001787354ac5845afcf03afa4004321eb8bbfebc37478','2026-12-04 21:03:48',0,1,'2026-12-04 15:23:47');
/*!40000 ALTER TABLE `password_reset_otps` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `transfer_requests`
--

DROP TABLE IF EXISTS `transfer_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `transfer_requests` (
  `request_id` int NOT NULL AUTO_INCREMENT,
  `from_ngo_id` int NOT NULL,
  `to_ngo_id` int NOT NULL,
  `category` varchar(50) NOT NULL,
  `requested_quantity` decimal(10,2) NOT NULL,
  `request_date` date NOT NULL,
  `status` varchar(20) DEFAULT 'Pending',
  `remarks` varchar(255) DEFAULT NULL,
  `approved_date` date DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`request_id`),
  KEY `from_ngo_id` (`from_ngo_id`),
  KEY `to_ngo_id` (`to_ngo_id`),
  CONSTRAINT `transfer_requests_ibfk_1` FOREIGN KEY (`from_ngo_id`) REFERENCES `ngos` (`ngo_id`),
  CONSTRAINT `transfer_requests_ibfk_2` FOREIGN KEY (`to_ngo_id`) REFERENCES `ngos` (`ngo_id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `transfer_requests`
--

LOCK TABLES `transfer_requests` WRITE;
/*!40000 ALTER TABLE `transfer_requests` DISABLE KEYS */;
INSERT INTO `transfer_requests` VALUES (1,1,2,'Clothes',10.00,'2026-10-10','Approved','Resource transfer request for testing','2026-10-19','2026-10-10 10:12:58'),(3,9,2,'Clothes',2.00,'2026-10-10','Approved','Request for transfer of 2 units of clothes from one NGO to another for distribution to needy beneficiaries.','2026-10-19','2026-10-10 15:17:21'),(4,2,9,'Books',5.00,'2026-10-27','Rejected','Reject functionality testing',NULL,'2026-10-27 05:29:42'),(5,1,2,'Clothes',5.00,'2026-11-10','Approved','Testing transfer automation','2026-11-10','2026-11-10 16:02:40'),(6,1,2,'Clothes',2.00,'2026-11-19','Rejected','',NULL,'2026-11-19 14:31:21'),(8,1,2,'Clothes',10.00,'2026-11-19','Approved','','2026-11-19','2026-11-19 15:58:41'),(11,1,2,'Clothes',3.00,'2026-11-20','Rejected','',NULL,'2026-11-20 15:30:39'),(12,1,2,'Clothes',5.00,'2026-11-20','Approved','Approval functionality final testing','2026-11-20','2026-11-20 16:44:20'),(13,1,2,'Clothes',1.00,'2026-11-20','Approved','Self approval validation testing','2026-11-23','2026-11-20 16:48:51'),(14,1,2,'Clothes',5.00,'2026-11-23','Approved','Quantity validation test','2026-11-23','2026-11-23 12:19:47'),(15,1,2,'Clothes',3.00,'2026-11-23','Rejected','Reject functionality testing',NULL,'2026-11-23 12:25:15'),(16,1,2,'Clothes',2.00,'2026-12-04','Approved','','2026-12-04','2026-12-04 10:07:27'),(17,1,2,'Clothes',10.00,'2026-12-04','Rejected','',NULL,'2026-12-04 15:00:35'),(18,1,9,'Books',2.00,'2026-12-04','Pending','',NULL,'2026-12-04 15:09:36'),(19,1,2,'Books',2.00,'2026-12-04','Rejected','',NULL,'2026-12-04 15:11:16'),(20,1,2,'Books',1.00,'2026-12-04','Approved','','2026-12-04','2026-12-04 15:20:35');
/*!40000 ALTER TABLE `transfer_requests` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-06 12:27:05
